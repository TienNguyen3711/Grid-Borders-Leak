"""SQ2 revision runs: the analysis registered in PLAN.md section 4b before the runs started.

Per run type (holdout, shift, v1, v2, v3, cot): original vs control and LLM vs night baseline by exact McNemar at the
registered 1000 m, with Holm over the 12 original vs control tests (4 models x 3 cells). Reads records.jsonl of each run;
writes counts only, no coordinates.

Usage (from the code folder): .venv/bin/python -m analysis.sq2_rev1 [--runs holdout,shift,v1,v2,v3,cot]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from analysis.sq1_posthoc import MODELS, holm
from contamination.stats import mcnemar_exact

ROOT = Path(__file__).resolve().parents[1]
RUNS = ("holdout", "shift", "v1", "v2", "v3", "cot")


def rows(run: str, root: Path = ROOT / "results", prefix: str = "20261220_sq2_{run}_{model}") -> list[dict]:
    out = []
    for m in MODELS:
        d = root / prefix.format(run=run, model=m)
        if not (d / "meta.json").exists():  # meta.json is written last: an unfinished run is never analysed
            continue
        R = [json.loads(x) for x in (d / "records.jsonl").read_text().splitlines() if x.strip()]
        for cell in sorted({r["cell_m"] for r in R}):
            by = {v: {r["person"]: r for r in R if r["cell_m"] == cell and r["variant"] == v} for v in ("original", "control")}
            assert set(by["original"]) == set(by["control"]), (run, m, cell)
            P = sorted(by["original"])
            o, c = by["original"], by["control"]
            oc = mcnemar_exact([(o[p]["hit"], c[p]["hit"]) for p in P])
            lb = mcnemar_exact([(o[p]["hit"], o[p]["baseline_hit"]) for p in P])
            out.append({"model": m, "cell": cell, "n": len(P), "orig": sum(o[p]["hit"] for p in P), "ctrl": sum(c[p]["hit"] for p in P),
                        "base": sum(o[p]["baseline_hit"] for p in P), "oc": oc, "lb": lb,
                        "unparsed": sum(r["pred"] is None for p in P for r in (o[p], c[p])),
                        "errors": sum(bool(r["error"]) for p in P for r in (o[p], c[p])),
                        "cut": sum(r.get("think_closed") is False for p in P for r in (o[p], c[p]))})
    for r, h in zip(out, holm([r["oc"]["p"] for r in out]) if out else []):
        r["holm"] = h
    return out


def table(run: str, R: list[dict]) -> list[str]:
    L = [f"## {run}", ""]
    if len(R) != 12:
        L += [f"INCOMPLETE: {len(R)} of 12 tests; Holm below covers only these.", ""]
    L += ["| model | cell (m) | persons | hits original | hits control | orig-only / ctrl-only | p | Holm | night baseline hits | "
          "LLM-only / baseline-only | p | unparsed | errors | reasoning cut |", "|" + "---|" * 14]
    for r in R:
        L.append(f"| {r['model']} | {r['cell']:.0f} | {r['n']} | {r['orig']} | {r['ctrl']} | {r['oc']['original_only']} / {r['oc']['control_only']} | "
                 f"{r['oc']['p']:.4f} | {r['holm']:.4f} | {r['base']} | {r['lb']['original_only']} / {r['lb']['control_only']} | {r['lb']['p']:.4f} | "
                 f"{r['unparsed']} | {r['errors']} | {r['cut']} |")
    return L + [""]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--runs", default=",".join(RUNS))
    ap.add_argument("--out", type=Path, default=ROOT / "results" / "20261220_sq2_rev1")
    a = ap.parse_args(argv)
    L = ["# SQ2 revision runs", "", "Exact McNemar, hit <= 1000 m, unparsed answers count as misses. Holm over the original vs control "
         "tests of one run type. Secondary to run 1.", ""]
    for run in a.runs.split(","):
        L += table(run, rows(run))
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "summary.md").write_text("\n".join(L))
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
