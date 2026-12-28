"""SQ3 raw decision counts (PLAN.md section 4b): TP / FP / FN / TN of every setting of the stored audits, with a mark for
bounds that the number of runs limits. Reads results.jsonl and design.json only; no mechanism runs.

Usage (from the code folder): .venv/bin/python -m audit.sq3_tables [run folder ...]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

NEAR = 0.05  # a bound this close to the design ceiling is limited by N
RUNS = ("results/20261216_sq3_audit", "results/20261218_sq3b_border_audit")


def rows_of(run: Path) -> list[dict]:
    design = json.loads((run / "design.json").read_text())
    top = design["ceiling_bonferroni"]
    out = []
    for line in (run / "results.jsonl").read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            r["tp"], r["tn"] = r["n_pos"] - r["fn"], r["n_neg"] - r["fp"]
            r["ceiling"], r["limited_by_n"] = top, r["eps_lb_bonferroni"] >= top - NEAR
            r["pair"] = r.get("neighbour") or r["level"]
            out.append(r)
    return out


def markdown(run: Path, rows: list[dict]) -> str:
    L = [f"## {run.name}", "",
         f"Ceiling of eps_LB at the Bonferroni level: {rows[0]['ceiling']:.2f}. 'limited by N': within {NEAR} of it, so the "
         "value shows what the runs can certify, not how much the output leaks.", "",
         "| mechanism | pair | border | eps | TP | FN | FP | TN | eps_LB 95% | eps_LB Bonferroni | note |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        above = r["eps_lb_bonferroni"] > r["eps"]
        note = "; ".join(x for x in ("above claimed eps" if above else "", "limited by N" if r["limited_by_n"] else "") if x)
        L.append(f"| {r['mechanism']} | {r['pair']} | {r['border']} | {r['eps']} | {r['tp']} | {r['fn']} | {r['fp']} | {r['tn']} | "
                 f"{r['eps_lb']:.2f} | {r['eps_lb_bonferroni']:.2f} | {note} |")
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("runs", nargs="*", type=Path, default=[Path(r) for r in RUNS])
    ap.add_argument("--out", type=Path, default=Path("results/20261220_sq3_tables"))
    a = ap.parse_args(argv)
    md = "# SQ3: raw decision counts\n\n" + "\n".join(markdown(r, rows_of(r)) for r in a.runs)
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "summary.md").write_text(md)
    print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
