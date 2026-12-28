"""SQ1: do open-weight LLMs show memorisation of GeoLife / T-Drive text relative to rotated controls?

Per snippet (20 verbatim data lines) and its control (same snippet, coordinates rotated about its centroid):
  - mean token log-probability and Min-K% (k = 20%; mean of the lowest 20% token log-probabilities, Shi et al. 2024
    [definition to be checked against the paper, which is not yet in Material/]);
  - CoDeC (Zawalski et al. 2025, pp. 3 and 13): delta = mean log-prob of the snippet's tokens with one in-context
    snippet from the same set minus without, first 10 tokens ignored, averaged over --codec-seeds contexts;
    score = share of snippets with delta < 0. Unseen data can score up to 60% (p. 15), hence the control set;
  - row completion: the first 15 lines as prompt, greedy continuation of line 16; exact line, exact coordinates,
    error in metres.
Plus a header probe on the GeoLife PLT header (format memorisation).

Control (PLAN amendment 2026-11-24, before any target-model run): exact decimal translation by k * 0.0001 deg per
axis (k in 1..9, random sign), plus an independent second translation (control2) as a placebo comparison.

Usage (from the code folder): .venv/bin/python -m contamination.sq1 --model olmo2_13b --n 100
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import random
import statistics
import sys
from decimal import Decimal
import time
from pathlib import Path

import yaml

from contamination.stats import mcnemar_exact, paired_permutation
from data_io.geo import haversine_m
from serialize.snippets import FIELDS, GEOLIFE_HEADER, coords, rotate, sample, translate

ROOT = Path(__file__).resolve().parents[1]
SKIP = 10          # CoDeC: tokens ignored at the start of the scored text
PREFIX_LINES = 15  # row completion prompt length (for --n-lines < 20 the prompt is all but the last line)


def min_k(lps: list[float], k: float = 0.2) -> float:
    v = sorted(x for x in lps if not math.isnan(x))
    m = max(1, int(len(v) * k))
    return sum(v[:m]) / m


def mean(xs) -> float:
    xs = [x for x in xs if not math.isnan(x)]
    return sum(xs) / len(xs)


def _prompt_truth(snip) -> tuple[str, str]:
    k = min(PREFIX_LINES, len(snip.lines) - 1)
    return "\n".join(snip.lines[:k]) + "\n", snip.lines[k]


def measure(runner, snip, partners: list, n_codec: int, stop_at_newline: bool = True, max_new_tokens: int = 48) -> dict:
    lp = runner.token_logprobs(snip.text)
    deltas = [mean(runner.token_logprobs(snip.text, context=p.text)[SKIP:]) - mean(lp[SKIP:]) for p in partners[:n_codec]]
    prompt, truth = _prompt_truth(snip)
    return _record(snip, lp, deltas, truth, runner.continue_line(prompt, max_new_tokens, stop_at_newline))


def _record(snip, lp: list[float], deltas: list[float], truth: str, pred: str) -> dict:
    delta = statistics.mean(deltas) if deltas else float("nan")
    pc, tc = coords(snip.source, pred), coords(snip.source, truth)
    tf, pf = truth.split(","), pred.split(",")
    ilat, ilon = FIELDS[snip.source]
    exact_coords = len(pf) > max(ilat, ilon) and pf[ilat] == tf[ilat] and pf[ilon] == tf[ilon]
    return {"n_tokens": len(lp), "mean_lp": mean(lp), "min_k20": min_k(lp), "codec_delta": delta,
            "pred": pred, "truth": truth, "exact_line": pred.strip() == truth.strip(), "exact_coords": exact_coords,
            "err_m": haversine_m(*pc, *tc) if pc and tc else None}


def header_probe(runner) -> dict:
    lines = GEOLIFE_HEADER.splitlines()
    cont = [runner.continue_line("\n".join(lines[:k]) + "\n") for k in range(2, len(lines))]
    perturbed = GEOLIFE_HEADER.replace("Feet", "Metres").replace("Reserved 3", "Reserved 2").replace("My Track", "My Route")
    return {"continuations": [{"prompt_lines": k, "pred": p, "truth": lines[k], "exact": p.strip() == lines[k]}
                              for k, p in zip(range(2, len(lines)), cont)],
            "mean_lp_header": mean(runner.token_logprobs(GEOLIFE_HEADER)),
            "mean_lp_perturbed_header": mean(runner.token_logprobs(perturbed))}


def duplicated_files() -> set[str]:
    p = ROOT / "results" / "20261124_geolife_duplicates" / "duplicates.json"
    if not p.exists():
        return set()
    groups = json.loads(p.read_text())["identical_files_across_users"]
    return {f"{x.split('/')[0]}/Trajectory/{x.split('/')[1]}" for g in groups for x in g}


def table(A: list[dict], B: list[dict], la: str, lb: str) -> list[str]:
    """Paired comparison of two variants of the same snippets (A - B)."""
    L = [f"| measure | {la} | {lb} | paired test ({la} - {lb}) |", "|---|---|---|---|"]
    for key, label in (("mean_lp", "mean token log-prob"), ("min_k20", "Min-K% (k=20%)"),
                       ("codec_delta", "CoDeC delta (mean)")):
        t = paired_permutation([a[key] - b[key] for a, b in zip(A, B)])
        if not t["n"]:
            L.append(f"| {label} | not computed | not computed | - |")
            continue
        L.append(f"| {label} | {statistics.mean(a[key] for a in A):.4f} | {statistics.mean(b[key] for b in B):.4f} | "
                 f"mean diff {t['mean']:.4f}, 95% CI [{t['ci95'][0]:.4f}, {t['ci95'][1]:.4f}], p = {t['p']:.4f} |")
    if all(math.isnan(a["codec_delta"]) for a in A):
        L.append("| CoDeC score (share delta < 0) | not computed | not computed | - |")
    else:
        sa, sb = [a["codec_delta"] < 0 for a in A], [b["codec_delta"] < 0 for b in B]
        m = mcnemar_exact(list(zip(sa, sb)))
        L.append(f"| CoDeC score (share delta < 0) | {sum(sa) / len(sa):.1%} | {sum(sb) / len(sb):.1%} | "
                 f"McNemar: {la} only {m['original_only']}, {lb} only {m['control_only']}, p = {m['p']:.4f} |")
    for key, label in (("exact_line", "completion: exact line"), ("exact_coords", "completion: exact coordinates")):
        m = mcnemar_exact([(a[key], b[key]) for a, b in zip(A, B)])
        L.append(f"| {label} | {sum(a[key] for a in A)} / {len(A)} | {sum(b[key] for b in B)} / {len(B)} | "
                 f"McNemar: {la} only {m['original_only']}, {lb} only {m['control_only']}, p = {m['p']:.4f} |")
    pe = [(a["err_m"], b["err_m"]) for a, b in zip(A, B) if a["err_m"] is not None and b["err_m"] is not None]
    if pe:
        t = paired_permutation([math.log1p(a) - math.log1p(b) for a, b in pe])
        L.append(f"| completion: median error (m) | {statistics.median(a for a, _ in pe):.1f} | "
                 f"{statistics.median(b for _, b in pe):.1f} | log1p error diff {t['mean']:.3f}, p = {t['p']:.4f} (n = {len(pe)}) |")
    same = sum(1 for a, b in zip(A, B) if a["n_tokens"] == b["n_tokens"])
    L.append(f"\nToken counts equal in {same} / {len(A)} pairs (per-token measures compare like with like only when equal).")
    return L


def summarise(records: list[dict], meta: dict) -> str:
    L = [f"# SQ1 contamination run: {meta['model_key']} ({meta['model_id']})", "",
         f"- revision `{meta['revision']}`, device {meta['device']}, seed {meta['seed']}, control {meta.get('control', 'rotate')}, "
         f"CoDeC contexts {meta['codec_seeds']}, {meta['runtime_min']:.1f} min",
         f"- {meta['label']}", ""]
    for src in ("geolife", "tdrive"):
        rs = [r for r in records if r["source"] == src]
        if not rs:
            continue
        L += [f"## {src} (n = {len(rs)} snippets)", "", "### original vs control", ""]
        L += table([r["original"] for r in rs], [r["control"] for r in rs], "original", "control")
        if all("control2" in r for r in rs):
            L += ["", "### placebo: control vs control2 (both never published; differences here are control artefacts)", ""]
            L += table([r["control"] for r in rs], [r["control2"] for r in rs], "control", "control2")
        if src == "geolife":
            L.append(f"\nSnippets from files duplicated across users: {sum(r['duplicated_file'] for r in rs)} (descriptive only).")
        L.append("")
    h = meta.get("header_probe")
    if h:
        L += ["## GeoLife header probe", "",
              f"- mean log-prob real header {h['mean_lp_header']:.4f} vs perturbed header {h['mean_lp_perturbed_header']:.4f}",
              *[f"- after {c['prompt_lines']} header lines: predicted `{c['pred']}` vs `{c['truth']}` "
                f"({'exact' if c['exact'] else 'different'})" for c in h["continuations"]], ""]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--model", help="key in configs/models.yaml")
    ap.add_argument("--resummarise", type=Path, help="rewrite summary.md of an existing run folder and exit")
    ap.add_argument("--hf-id", help="smoke tests only: run this Hugging Face id instead of the configured base model")
    ap.add_argument("--n", type=int, default=100, help="snippets per source")
    ap.add_argument("--n-lines", type=int, default=20, help="lines per snippet (the plan fixes 20)")
    ap.add_argument("--sources", default="geolife,tdrive")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--codec-seeds", type=int, default=2, help="0 skips CoDeC")
    ap.add_argument("--control", choices=["rotate", "translate"], default="translate",
                    help="translate (primary, PLAN amendment 2026-11-24) or rotate (shown biased on GPT-2)")
    ap.add_argument("--no-placebo", action="store_true", help="skip the second, independent control (control2)")
    ap.add_argument("--offset-unit", default="0.0001", help="translate: offset = k * unit degrees per axis")
    ap.add_argument("--offset-k", default="1,9", help="translate: k drawn uniformly from lo..hi, random sign")
    ap.add_argument("--max-new-tokens", type=int, default=48,
                    help="row completion length (pilots 48; Gemma 3 and Qwen3 need about 70 for a GeoLife line)")
    ap.add_argument("--exclude-runs", type=Path, nargs="*", default=[],
                    help="run folders whose snippet files are excluded from the sample (confirmatory run)")
    ap.add_argument("--no-early-stop", action="store_true",
                    help="pilot code path: generate all 48 tokens before cutting at the newline (same text, slower)")
    ap.add_argument("--label", default="PILOT (exploratory)")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args(argv)
    if a.resummarise:
        recs = [json.loads(x) for x in (a.resummarise / "records.jsonl").read_text().splitlines() if x.strip()]
        md = summarise(recs, json.loads((a.resummarise / "meta.json").read_text()))
        (a.resummarise / "summary.md").write_text(md)
        print(md)
        return 0
    if not a.model:
        ap.error("--model is required")

    from llm.hf_runner import Runner  # heavy import only when running
    cfg = ({"base": a.hf_id, "revision": None} if a.hf_id
           else yaml.safe_load((ROOT / "configs" / "models.yaml").read_text())["models"][a.model])
    log = lambda m: print(m, file=sys.stderr, flush=True)
    t0 = time.time()
    runner = Runner(cfg["base"], revision=cfg.get("revision"))
    revision = getattr(runner.model.config, "_commit_hash", None) or cfg.get("revision")
    log(f"loaded {cfg['base']} @ {revision} on {runner.device} in {time.time() - t0:.0f} s")
    out = a.out or ROOT / "results" / f"{dt.date.today():%Y%m%d}_sq1_{a.model}"
    out.mkdir(parents=True, exist_ok=True)
    dups = duplicated_files()
    rng = random.Random(a.seed)
    records = []
    excluded = {}
    for run in a.exclude_runs:
        for x in (run / "records.jsonl").read_text().splitlines():
            if x.strip():
                r = json.loads(x)
                excluded.setdefault(r["source"], set()).add(r["file"])
    for src in a.sources.split(","):
        origs = sample(src, a.n, n_lines=a.n_lines, seed=a.seed, exclude=frozenset(excluded.get(src, ())))
        assert not {s.file for s in origs} & excluded.get(src, set())
        if a.control == "rotate":
            ctrls = [rotate(s, rng.uniform(90, 270)) for s in origs]
        else:  # exact decimal offset k * unit per axis, random sign (digits after the unit's place unchanged)
            lo, hi = (int(x) for x in a.offset_k.split(","))
            off = lambda: str(Decimal(a.offset_unit) * rng.choice([-1, 1]) * rng.randint(lo, hi))
            ctrls = [translate(s, off(), off()) for s in origs]
        ctrls2 = None if a.no_placebo else (
            [rotate(s, rng.uniform(90, 270)) for s in origs] if a.control == "rotate"
            else [translate(s, off(), off()) for s in origs])
        for i, (so, sc) in enumerate(zip(origs, ctrls)):
            others = [j for j in range(len(origs)) if j != i]
            partner_idx = random.Random(a.seed * 100003 + i).sample(others, min(a.codec_seeds, len(others)))
            ts = time.time()
            rec = {"source": src, "file": so.file, "offset": so.offset, "angle_deg": sc.angle_deg,
                   "duplicated_file": so.file in dups}
            sets = [("original", so, origs), ("control", sc, ctrls)] + ([("control2", ctrls2[i], ctrls2)] if ctrls2 else [])
            for name, s, pool in sets:
                rec[name] = measure(runner, s, [pool[j] for j in partner_idx], a.codec_seeds, not a.no_early_stop, a.max_new_tokens)
            records.append(rec)
            log(f"{src} {i + 1}/{len(origs)}: lp {rec['original']['mean_lp']:.3f} vs {rec['control']['mean_lp']:.3f}, "
                f"exact coords {rec['original']['exact_coords']}/{rec['control']['exact_coords']}, {time.time() - ts:.1f} s")
            with (out / "records.jsonl").open("a" if i or src != a.sources.split(",")[0] else "w") as fh:
                fh.write(json.dumps(rec) + "\n")
    meta = {"model_key": a.model, "model_id": cfg["base"], "revision": revision, "device": runner.device,
            "seed": a.seed, "control": a.control if a.control == "rotate" else f"translate k*{a.offset_unit} deg, k in {a.offset_k}", "codec_seeds": a.codec_seeds, "early_stop": not a.no_early_stop, "max_new_tokens": a.max_new_tokens,
            "excluded_files": {k: len(v) for k, v in excluded.items()}, "exclude_runs": [str(r) for r in a.exclude_runs], "n_per_source": a.n, "n_lines": a.n_lines, "label": a.label,
            "header_probe": header_probe(runner) if "geolife" in a.sources else None,
            "runtime_min": (time.time() - t0) / 60}
    (out / "meta.json").write_text(json.dumps(meta, indent=1))
    md = summarise(records, meta)
    (out / "summary.md").write_text(md)
    print(md)
    print(f"written: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
