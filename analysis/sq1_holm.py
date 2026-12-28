"""SQ1 confirmatory analysis: Holm over the 24 primary tests (PLAN.md section 2, plan of 2026-11-24 as amended
2026-11-25 and 2026-12-09), placebo comparisons and the equal-token-count sensitivity analysis.
Test (2) is the paired permutation on the CoDeC delta (amendment 2026-12-09, post hoc).
Usage (from the code folder): .venv/bin/python -m analysis.sq1_holm
"""
import json, sys, statistics
from pathlib import Path

from contamination.stats import paired_permutation, mcnemar_exact
models = ["llama31_8b", "olmo2_13b", "gemma3_12b", "qwen3_14b"]
rows = []; plac = []; sens = []
for m in models:
    recs = [json.loads(x) for x in Path(f"results/20261207_sq1conf_{m}/records.jsonl").read_text().splitlines() if x.strip()]
    for src in ("geolife", "tdrive"):
        R = [r for r in recs if r["source"] == src]
        assert len(R) == 500, (m, src, len(R))
        for a, b, lab, out in (("original", "control", "main", rows), ("control", "control2", "placebo", plac)):
            A = [r[a] for r in R]; B = [r[b] for r in R]
            t1 = paired_permutation([x["min_k20"] - y["min_k20"] for x, y in zip(A, B)])
            t2 = paired_permutation([x["codec_delta"] - y["codec_delta"] for x, y in zip(A, B)])
            t3 = mcnemar_exact([(x["exact_coords"], y["exact_coords"]) for x, y in zip(A, B)])
            sd = statistics.stdev([x["min_k20"] - y["min_k20"] for x, y in zip(A, B)])
            out += [(m, src, "MinK", t1["mean"], t1["p"], t1["mean"]/sd),
                    (m, src, "CoDeC", t2["mean"], t2["p"], None),
                    (m, src, "ExactCoord", f'{sum(x["exact_coords"] for x in A)} vs {sum(y["exact_coords"] for y in B)}', t3["p"], None)]
        E = [r for r in R if r["original"]["n_tokens"] == r["control"]["n_tokens"]]
        s1 = paired_permutation([r["original"]["min_k20"] - r["control"]["min_k20"] for r in E])
        s2 = paired_permutation([r["original"]["codec_delta"] - r["control"]["codec_delta"] for r in E])
        sens.append((m, src, len(E), s1["mean"], s1["p"], s2["mean"], s2["p"]))
def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i]); adj = [0]*len(ps); run = 0
    for k, i in enumerate(order):
        run = max(run, min(1, (len(ps)-k)*ps[i])); adj[i] = run
    return adj
adj = holm([r[4] for r in rows])
print("PRIMARY (original - control), Holm over 24")
for r, a in zip(rows, adj):
    eff = f"{r[3]:+.5f}" if isinstance(r[3], float) else r[3]
    dz = f" dz={r[5]:+.3f}" if r[5] is not None else ""
    print(f"{r[0]:11s} {r[1]:7s} {r[2]:10s} {eff:>12s}{dz:12s} p={r[4]:.4f} holm={a:.4f}{'  *' if a < 0.05 else ''}")
print("\nPLACEBO (control - control2), unadjusted")
for r in plac:
    eff = f"{r[3]:+.5f}" if isinstance(r[3], float) else r[3]
    print(f"{r[0]:11s} {r[1]:7s} {r[2]:10s} {eff:>12s} p={r[4]:.4f}{'  <0.05' if r[4] < 0.05 else ''}")
print("\nEQUAL-TOKEN-COUNT pairs (original - control)")
for s in sens:
    print(f"{s[0]:11s} {s[1]:7s} n={s[2]:3d} MinK {s[3]:+.5f} p={s[4]:.4f} | CoDeC {s[5]:+.5f} p={s[6]:.4f}")
