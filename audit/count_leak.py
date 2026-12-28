"""SQ3: two leaks outside the grid border (PLAN.md section 4b).

1. Output count. As released, each mechanism returns as many trajectories as its input holds. Under add/remove adjacency
   the test "count > |D|" then separates D from D + one trajectory without error, so no finite eps holds. The audits
   fixed the output size; here the code runs as released.
2. PrivTrace's first-level grid size K comes from the exact number of points (discretization/divide.py), whatever the
   border. Reported for the inputs the audits compared.

Usage: .venv/bin/python -m audit.count_leak [--runs 20]
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from audit.pairs import PublicGrid, canary, margin_canary, outlier_index, removed_person
from mechanisms.dp import adatrace, ldptrace, privtrace
from mechanisms.dp.data import sample_dataset


def privtrace_k(trajs) -> int:
    """discretization/divide.py, level1_divide_parameter: floor(sqrt(points / 600)), at most 60."""
    return min(60, math.floor(math.sqrt(sum(len(t.xy) for t in trajs) / 600)))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--runs", type=int, default=20)
    ap.add_argument("--eps", type=float, default=1.0)
    ap.add_argument("--out", type=Path, default=Path("results/20261220_sq3_count_leak"))
    a = ap.parse_args(argv)
    D = sample_dataset(20, seed=3)
    pg = PublicGrid.beijing()
    plus = list(D) + [canary(D, pg)[0]]
    counts = {}
    for name, d in (("D", D), ("D + canary", plus)):
        counts[name] = {
            "LDPTrace": sorted({len(ldptrace.run(d, a.eps, s)) for s in range(a.runs)}),
            "AdaTrace": sorted({len(o) for o in adatrace.run_many(d, a.eps, a.runs)}),
            "PrivTrace": sorted({len(privtrace.run(d, a.eps, s)) for s in range(a.runs)})}
        print(name, len(d), counts[name], flush=True)
    i_out, (person, _, _) = outlier_index(D), removed_person(D, pg)
    inputs = {"D": D, "D + canary (audit 1)": plus, "D - person (audit 1)": [t for t in D if t.person != person],
              "D + margin canary (audit 2, N1)": list(D) + [margin_canary(D, pg)[0]],
              "D - outlier (audit 2, N2)": [t for i, t in enumerate(D) if i != i_out]}
    ks = {k: {"points": sum(len(t.xy) for t in v), "K": privtrace_k(v)} for k, v in inputs.items()}
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "counts.json").write_text(json.dumps({"eps": a.eps, "runs": a.runs, "|D|": len(D), "counts": counts,
                                                   "privtrace_K": ks}, indent=1))
    L = ["# SQ3: output count and PrivTrace grid size", "",
         f"Code as released (output size not fixed), eps = {a.eps:g}, {a.runs} runs per mechanism and input.", "",
         "| input | trajectories in | LDPTrace out | AdaTrace out | PrivTrace out |", "|---|---|---|---|---|"]
    for name, d in (("D", D), ("D + canary", plus)):
        L.append(f"| {name} | {len(d)} | " + " | ".join(", ".join(map(str, counts[name][m])) for m in
                                                          ("LDPTrace", "AdaTrace", "PrivTrace")) + " |")
    L += ["", "PrivTrace first-level grid size K (from the exact point count, not fixed in any audit):", "",
          "| input | points | K |", "|---|---|---|"] + [f"| {k} | {v['points']} | {v['K']} |" for k, v in ks.items()]
    (a.out / "summary.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
