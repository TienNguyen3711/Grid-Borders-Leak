"""SQ1 secondary membership scores on the confirmatory snippets (PLAN.md section 4b): Min-K%++, loss / zlib ratio and the
log-ratio to OLMo 2, plus control3 (translation at the third decimal). One forward pass per text, no generation.

The snippets are rebuilt and checked against the stored runs; the recomputed mean log-probability is compared with the
stored one, so a drift in software or weights shows up.

Usage (from the code folder):
  .venv/bin/python -m contamination.sq1_rescore --plan
  .venv/bin/python -m contamination.sq1_rescore --model olmo2_13b          # one run per model; resumable
  .venv/bin/python -m contamination.sq1_rescore --summarise
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
import zlib
from pathlib import Path

import numpy as np
import yaml

from analysis.sq1_posthoc import MODELS, SOURCES, holm, tost
from contamination.rebuild import ROOT, confirmatory
from contamination.stats import paired_permutation

VARIANTS = ("original", "control", "control2", "control3")
REF = "olmo2_13b"  # reference model: its pretraining corpus is known not to hold the rows
OUT = ROOT / "results" / "20261220_sq1_rescore"


def min_k_pp(lp, mu, sd, k: float = 0.2) -> float:
    """Min-K%++ (Zhang et al., ICLR 2025): mean of the lowest k of (log p - mu) / sd over the tokens."""
    lp, mu, sd = (np.asarray(x, float) for x in (lp, mu, sd))
    z = (lp - mu) / np.maximum(sd, 1e-6)
    z = np.sort(z[~np.isnan(z)])
    return float(z[:max(1, int(len(z) * k))].mean())


def scores(text: str, lp, mu, sd) -> dict:
    nll = -float(np.nansum(lp))
    return {"n_tokens": len(lp), "mean_lp": float(np.nanmean(lp)), "min_k_pp": min_k_pp(lp, mu, sd), "nll": nll,
            "loss_zlib": nll / math.log(2) / (8 * len(zlib.compress(text.encode(), 9)))}


def run(model: str, limit: int | None, out: Path) -> None:
    from llm.hf_runner import Runner
    S = confirmatory(control3=True)
    cfg = yaml.safe_load((ROOT / "configs" / "models.yaml").read_text())["models"][model]
    runner = Runner(cfg["base"], revision=cfg["revision"])
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"scores_{model}.jsonl"
    done = {(r["source"], r["i"]) for r in map(json.loads, path.open())} if path.exists() else set()
    t0, k = time.time(), 0
    for src in SOURCES:
        for i in range(len(S[src]["original"]))[:limit]:
            if (src, i) in done:
                continue
            rec, tok = {"source": src, "i": i}, {}
            for v in VARIANTS:
                text = S[src][v][i].text
                st = runner.token_stats(text)
                rec[v] = scores(text, *st)
                tok[v] = np.array(st, dtype=np.float32)
            (out / f"tokens_{model}").mkdir(exist_ok=True)
            np.savez_compressed(out / f"tokens_{model}" / f"tokens_{src}_{i:03d}.npz", **tok)
            with path.open("a") as fh:
                fh.write(json.dumps(rec) + "\n")
            k += 1
            print(f"{model} {src} {i + 1}: {(time.time() - t0) / k:.2f} s per snippet", file=sys.stderr, flush=True)


def summarise(out: Path) -> str:
    D = {m: {(r["source"], r["i"]): r for r in map(json.loads, p.open())}
         for m in MODELS if (p := out / f"scores_{m}.jsonl").exists()}
    stored = {m: {} for m in D}
    for m in D:
        seen = {s: 0 for s in SOURCES}
        for r in map(json.loads, (ROOT / f"results/20261207_sq1conf_{m}/records.jsonl").open()):
            stored[m][(r["source"], seen[r["source"]])] = r
            seen[r["source"]] += 1
    L = ["# SQ1: secondary membership scores (post hoc design, new forward passes)", "",
         "| model | snippets | largest absolute difference to the stored mean log-prob |", "|---|---|---|"]
    for m, R in D.items():
        L.append(f"| {m} | {len(R)} | {max(abs(r[v]['mean_lp'] - stored[m][k][v]['mean_lp']) for k, r in R.items() for v in VARIANTS[:3]):.2e} |")
    score = {"Min-K%++": lambda m, k, v: D[m][k][v]["min_k_pp"], "loss / zlib": lambda m, k, v: D[m][k][v]["loss_zlib"],
             "log-ratio to OLMo 2": lambda m, k, v: D[REF][k][v]["nll"] - D[m][k][v]["nll"]}
    rows = []
    for name, f in score.items():
        for m in D:
            if name.startswith("log-ratio") and (m == REF or REF not in D):
                continue
            for s in SOURCES:
                K = [k for k in D[m] if k[0] == s and (not name.startswith("log-ratio") or k in D[REF])]
                for a, b in (("original", "control"), ("original", "control3"), ("control", "control2")):
                    d = [f(m, k, a) - f(m, k, b) for k in K]
                    if len(d) > 2:
                        rows.append((name, m, s, f"{a} - {b}", tost(d), paired_permutation(d)["p"]))
    prim = [r for r in rows if r[0] == "Min-K%++" and r[3] == "original - control"]
    adj = {r[:4]: h for r, h in zip(prim, holm([r[5] for r in prim]))}
    L += ["", f"Holm over the {len(prim)} Min-K%++ tests (original - control); all other rows unadjusted. Memorisation predicts a "
          "higher Min-K%++ and log-ratio and a lower loss / zlib for the original. control - control2 is the placebo.", "",
          "| score | model | dataset | comparison | n | dz | 90% CI | p | Holm |", "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        t = r[4]
        h = f"{adj[r[:4]]:.4f}" if r[:4] in adj else "-"
        L.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {t['n']} | {t['dz']:+.3f} | [{t['ci90'][0]:+.3f}, {t['ci90'][1]:+.3f}] | {r[5]:.4f} | {h} |")
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--plan", action="store_true", help="rebuild and check the snippets only, no model")
    ap.add_argument("--model", choices=MODELS)
    ap.add_argument("--limit", type=int, help="snippets per dataset (timing tests; use another --out)")
    ap.add_argument("--summarise", action="store_true")
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args(argv)
    if a.plan:
        S = confirmatory(control3=True)
        print(f"rebuilt {sum(len(v['original']) for v in S.values())} snippets x {len(VARIANTS)} variants; stored line 16 "
              f"equal in original, control and control2; {sum(len(s.text) for v in S.values() for c in v.values() for s in c):,} characters per model")
    if a.model:
        run(a.model, a.limit, a.out)
    if a.summarise:
        md = summarise(a.out)
        (a.out / "summary.md").write_text(md)
        print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
