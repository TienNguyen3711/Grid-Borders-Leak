"""SQ3 self-checks (PLAN.md section 4): the audit must
  1. never (beyond its 5% error rate) find a violation in a correct Laplace mechanism, and get close to eps;
  2. detect the planted bug (noise calibrated to 2*eps while eps is claimed).

Usage: python -m audit.selfcheck [--n 500 1000] [--eps 0.5 1 2] [--repeats 200] [--out results/<dir>]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import statistics as st

from audit.bounds import ceiling
from audit.harness import audit
from audit.reference import identity, laplace_count, laplace_count_buggy, pair


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, nargs="+", default=[500, 1000])
    ap.add_argument("--eps", type=float, nargs="+", default=[0.5, 1.0, 2.0])
    ap.add_argument("--repeats", type=int, default=200)
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    out = pathlib.Path(a.out or f"results/{dt.date.today():%Y%m%d}_sq3_selfcheck")
    out.mkdir(parents=True, exist_ok=True)
    d_neg, d_pos = pair()
    rows = []
    for n in a.n:
        for eps in a.eps:
            for name, mech, true_eps in (("correct", laplace_count, eps), ("bug_2eps", laplace_count_buggy, 2 * eps)):
                lbs = [audit(mech, identity, d_neg, d_pos, eps, n, n, seed=r).eps_lb for r in range(a.repeats)]
                row = {"n": n, "eps_claimed": eps, "mechanism": name, "eps_true": true_eps,
                       "ceiling": round(ceiling(n), 3), "repeats": a.repeats,
                       "eps_lb_median": round(st.median(lbs), 3), "eps_lb_max": round(max(lbs), 3),
                       "share_lb_above_claim": sum(x > eps for x in lbs) / a.repeats,
                       "share_lb_above_true": sum(x > true_eps for x in lbs) / a.repeats}
                rows.append(row)
                print(json.dumps(row), flush=True)
    (out / "selfcheck.json").write_text(json.dumps(rows, indent=1))
    lines = ["# SQ3 self-check: Laplace counting query, D vs D + one record, score = output",
             "", f"{a.repeats} independent audits per row (threshold runs = main runs = N, separate seeds).", "",
             "| N | eps claimed | mechanism | true eps | median eps_LB | max eps_LB | share eps_LB > claim | share eps_LB > true |",
             "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['n']} | {r['eps_claimed']} | {r['mechanism']} | {r['eps_true']} | {r['eps_lb_median']} | "
                     f"{r['eps_lb_max']} | {r['share_lb_above_claim']:.3f} | {r['share_lb_above_true']:.3f} |")
    lines += ["", "Pass criteria: correct -> share eps_LB > true eps <= 0.05 (the 95% guarantee); "
              "bug -> share eps_LB > claim high (detection power)."]
    (out / "summary.md").write_text("\n".join(lines) + "\n")
    print("written:", out)


if __name__ == "__main__":
    main()
