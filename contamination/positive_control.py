"""SQ1 positive control (PLAN.md section 4b): would the three SQ1 tests see GeoLife rows that a model HAS trained on?

A LoRA adapter is trained on GeoLife snippets from files used in no other run, repeated 0, 1, 10 or 100 times in one
shuffled training set. Originals (trained) are then compared with their untrained controls level by level, with the
measures of contamination.sq1. Level 0 is the false-positive check: the adapter saw the format but not those rows.

TRAINING NEEDS THE AUTHOR'S EXPLICIT APPROVAL (Research/CLAUDE.md). Without --train this only prints the plan.

Usage (from the code folder): .venv/bin/python -m contamination.positive_control            # plan only
"""
from __future__ import annotations

import argparse
import gc
import json
import math
import random
import statistics
import sys
import time
from pathlib import Path

import torch
import yaml
from scipy import stats
from torch import nn

from contamination.rebuild import REFERENCE, ROOT, _offset, used_files
from serialize.snippets import sample, translate

LEVELS = (0, 1, 10, 100)
TARGETS = ("q_proj", "k_proj", "v_proj", "o_proj", "up_proj", "down_proj", "gate_proj")


class LoRA(nn.Module):
    """base(x) + scale * x A' B' with a frozen base; B starts at zero, so the model is unchanged before training."""

    def __init__(self, base: nn.Linear, r: int, alpha: float):
        super().__init__()
        self.base, self.scale = base, alpha / r
        w = base.weight
        self.A = nn.Parameter(torch.empty(r, base.in_features, device=w.device, dtype=torch.float32))
        self.B = nn.Parameter(torch.zeros(base.out_features, r, device=w.device, dtype=torch.float32))
        nn.init.kaiming_uniform_(self.A, a=math.sqrt(5))

    def forward(self, x):
        return self.base(x) + (x.float() @ self.A.T @ self.B.T * self.scale).to(x.dtype)


def add_lora(model: nn.Module, r: int = 16, alpha: float = 32) -> list[nn.Parameter]:
    """Freeze the model, wrap every target projection, return the trainable parameters."""
    model.requires_grad_(False)
    todo = [(m, n, c) for m in model.modules() for n, c in m.named_children() if n in TARGETS and isinstance(c, nn.Linear)]
    for parent, name, child in todo:
        setattr(parent, name, LoRA(child, r, alpha))
    return [p for p in model.parameters() if p.requires_grad]


def design(n: int, seed: int) -> dict[int, dict[str, list]]:
    """n snippets per level, originals and controls, from GeoLife files that no earlier run used."""
    runs = [*json.loads((REFERENCE / "meta.json").read_text())["exclude_runs"], REFERENCE]
    used = used_files(runs)["geolife"]
    S = sample("geolife", n * len(LEVELS), seed=seed, exclude=frozenset(used))
    assert len(S) == n * len(LEVELS) and not {s.file for s in S} & used
    rng = random.Random(f"positive-{seed}")
    return {lv: {"original": (o := S[k * n:(k + 1) * n]),
                 "control": [translate(s, _offset(rng, "0.0001"), _offset(rng, "0.0001")) for s in o]}
            for k, lv in enumerate(LEVELS)}


def schedule(D: dict, seed: int) -> list[str]:
    seq = [s.text for lv in LEVELS for s in D[lv]["original"] for _ in range(lv)]
    random.Random(f"order-{seed}").shuffle(seq)
    return seq


def power(dz: float, n: int = 500, alpha: float = 0.05 / 24) -> float:
    """Two-sided power at n pairs and the strictest Holm step of the confirmatory family (normal approximation)."""
    z = stats.norm.ppf(1 - alpha / 2)
    return float(stats.norm.sf(z - abs(dz) * math.sqrt(n)) + stats.norm.cdf(-z - abs(dz) * math.sqrt(n)))


def free_memory() -> None:
    """Return cached MPS blocks to the system (memory only; the computation is unchanged). Added 2026-12-22 after the
    first attempt grew to 60 GB on this 64 GB Mac and slowed to 212 s per step from swapping."""
    gc.collect()
    if torch.backends.mps.is_available():
        torch.mps.empty_cache()


def mem_gb() -> float:
    return torch.mps.driver_allocated_memory() / 2**30 if torch.backends.mps.is_available() else 0.0


def train(runner, params, seq: list[str], lr: float, batch: int, log) -> list[float]:
    opt, losses, t0 = torch.optim.AdamW(params, lr=lr, weight_decay=0.0), [], time.time()
    runner.model.train()
    for i in range(0, len(seq), batch):
        part = seq[i:i + batch]
        tot = 0.0
        for text in part:  # gradient accumulation: one text at a time, no padding
            ids = torch.tensor([runner.bos + runner._ids(text)], device=runner.device)
            logits = runner.model(ids).logits[0, :-1].float()
            loss = nn.functional.cross_entropy(logits, ids[0, 1:]) / len(part)
            loss.backward()
            tot += loss.item()
        opt.step()
        opt.zero_grad(set_to_none=True)
        free_memory()
        losses.append(tot)
        if len(losses) % 25 == 0:
            log(f"step {len(losses)} / {math.ceil(len(seq) / batch)}: loss {tot:.4f}, {(time.time() - t0) / len(losses):.1f} s per step, "
                f"MPS {mem_gb():.1f} GB")
    runner.model.eval()
    return losses


def evaluate(runner, D: dict, codec_seeds: int, out: Path, tag: str) -> list[dict]:
    from contamination.sq1 import measure
    recs = []
    with (out / f"records_{tag}.jsonl").open("w") as fh:
        for lv in LEVELS:
            n = len(D[lv]["original"])
            for i in range(n):
                mates = random.Random(i).sample([j for j in range(n) if j != i], min(codec_seeds, n - 1))
                rec = {"level": lv, "i": i, **{v: measure(runner, D[lv][v][i], [D[lv][v][j] for j in mates], codec_seeds,
                                                          max_new_tokens=96) for v in ("original", "control")}}
                recs.append(rec)
                fh.write(json.dumps(rec) + "\n")
    return recs


def report(recs: list[dict], title: str) -> list[str]:
    from contamination.stats import mcnemar_exact, paired_permutation
    L = [f"## {title}", "", "| repetitions | n | Min-K% dz (p) | power at n = 500 | CoDeC delta dz (p) | power at n = 500 | "
         "exact coordinates, trained / control (p) |", "|---|---|---|---|---|---|---|"]
    for lv in LEVELS:
        R, cols = [r for r in recs if r["level"] == lv], []
        for k in ("min_k20", "codec_delta"):
            d = [r["original"][k] - r["control"][k] for r in R]
            dz = statistics.mean(d) / statistics.stdev(d)
            cols += [f"{dz:+.2f} ({paired_permutation(d)['p']:.4f})", f"{power(dz):.2f}"]
        pairs = [(r["original"]["exact_coords"], r["control"]["exact_coords"]) for r in R]
        L.append(f"| {lv} | {len(R)} | {' | '.join(cols)} | {sum(a for a, _ in pairs)} / {sum(b for _, b in pairs)} "
                 f"({mcnemar_exact(pairs)['p']:.4f}) |")
    return L + [""]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--train", action="store_true", help="really train (needs the author's explicit approval)")
    ap.add_argument("--model", default="llama31_8b")
    ap.add_argument("--n", type=int, default=100, help="snippets per repetition level")
    ap.add_argument("--rank", type=int, default=16)
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--batch", type=int, default=4)
    ap.add_argument("--codec-seeds", type=int, default=5)
    ap.add_argument("--seed", type=int, default=5)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--before-from", type=Path, help="reuse records_before.jsonl of an interrupted attempt (same model, "
                    "revision, n and seed; the untrained model is deterministic, so the records are the same)")
    a = ap.parse_args(argv)
    D = design(a.n, a.seed)
    seq = schedule(D, a.seed)
    print(f"{a.model}: {a.n} GeoLife snippets per level {LEVELS}, from {a.n * len(LEVELS)} files used nowhere else; {len(seq):,} training "
          f"texts ({sum(map(len, seq)):,} characters), {math.ceil(len(seq) / a.batch):,} optimiser steps of {a.batch}; LoRA r = {a.rank}, "
          f"lr {a.lr}; evaluation before and after on {2 * len(LEVELS) * a.n} texts")
    if not a.train:
        print("plan only: nothing trained")
        return 0
    from llm.hf_runner import Runner
    out = a.out or ROOT / "results" / f"{time.strftime('%Y%m%d')}_sq1_positive_{a.model}"
    out.mkdir(parents=True, exist_ok=False)
    log = lambda m: print(m, file=sys.stderr, flush=True)
    cfg = yaml.safe_load((ROOT / "configs" / "models.yaml").read_text())["models"][a.model]
    torch.manual_seed(a.seed)
    runner = Runner(cfg["base"], revision=cfg["revision"])
    if a.before_from:
        before = [json.loads(x) for x in a.before_from.read_text().splitlines() if x.strip()]
        assert len(before) == len(LEVELS) * a.n, (len(before), len(LEVELS) * a.n)
        (out / "records_before.jsonl").write_text(a.before_from.read_text())
        log(f"before-training records reused from {a.before_from} ({len(before)} rows)")
    else:
        before = evaluate(runner, D, a.codec_seeds, out, "before")
    free_memory()
    log(f"MPS {mem_gb():.1f} GB before training")
    params = add_lora(runner.model, a.rank, 2 * a.rank)
    losses = train(runner, params, seq, a.lr, a.batch, log)
    from safetensors.torch import save_file
    save_file({n: p.detach().cpu() for n, p in runner.model.named_parameters() if p.requires_grad}, out / "adapter.safetensors")
    after = evaluate(runner, D, a.codec_seeds, out, "after")
    (out / "meta.json").write_text(json.dumps({**{k: (str(v) if isinstance(v, Path) else v) for k, v in vars(a).items() if k != "out"}, "revision": cfg["revision"],
                                               "levels": LEVELS, "losses": losses}, indent=1))
    L = ["# SQ1 positive control", "", *report(before, "Before training (every level is a null)"), *report(after, "After training")]
    (out / "summary.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
