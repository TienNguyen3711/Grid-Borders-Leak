"""SQ3: time one run of each mechanism on a provisional D, as released and with a fixed public border
(PLAN.md section 4: "measure one run per mechanism before fixing N"). Writes only timings and sizes, no coordinates.

Usage: python -m audit.timing [--persons 20] [--runs 5] [--out results/<dir>]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import statistics as st
import time

from mechanisms.dp import adatrace, ldptrace, privtrace
from mechanisms.dp.data import public_bounds_km, sample_dataset


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--persons", type=int, default=20)
    ap.add_argument("--runs", type=int, default=5)
    ap.add_argument("--eps", type=float, default=1.0)
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    out = pathlib.Path(a.out or f"results/{dt.date.today():%Y%m%d}_sq3_timing")
    out.mkdir(parents=True, exist_ok=True)
    D = sample_dataset(a.persons, seed=3)
    info = {"persons": a.persons, "trajectories": len(D), "points": int(sum(len(t.xy) for t in D)),
            "thin_s": 60, "eps": a.eps, "runs": a.runs}
    pb = public_bounds_km()
    rows = []
    for name, mod in (("LDPTrace", ldptrace), ("PrivTrace", privtrace), ("AdaTrace", adatrace)):
        for mode, kw in (("released", {}), ("public border", {"bounds": pb})):
            mod.run(D, a.eps, 999, **kw)  # warm-up (imports, JIT, caches)
            ts, sizes = [], []
            if mod is adatrace:
                t0 = time.time()
                outs = adatrace.run_many(D, a.eps, a.runs, **kw)
                ts = [(time.time() - t0) / a.runs] * a.runs
                sizes = [len(o) for o in outs]
            else:
                for s in range(a.runs):
                    t0 = time.time()
                    o = mod.run(D, a.eps, s, **kw)
                    ts.append(time.time() - t0)
                    sizes.append(len(o))
            r = {"mechanism": name, "mode": mode, "sec_per_run_median": round(st.median(ts), 2),
                 "sec_per_run_max": round(max(ts), 2), "output_trajectories": sorted(set(sizes)),
                 "hours_for_4000_runs_1_core": round(4000 * st.median(ts) / 3600, 2)}
            rows.append(r)
            print(json.dumps(r), flush=True)
    (out / "timing.json").write_text(json.dumps({"dataset": info, "rows": rows}, indent=1))
    lines = [f"# SQ3 timing, {dt.date.today()}", "",
             f"Provisional D: {a.persons} GeoLife persons (seed 3), {info['trajectories']} trajectories, "
             f"{info['points']} points after thinning to one point per 60 s; eps = {a.eps}; {a.runs} timed runs "
             "after one warm-up. AdaTrace: one JVM for all runs (mean per run).", "",
             "4000 runs = N = 1000 threshold + 1000 main runs on each of the two inputs (one setting).", "",
             "| mechanism | mode | s/run (median) | s/run (max) | output trajectories | h for 4000 runs, 1 core |",
             "|---|---|---|---|---|---|"]
    lines += [f"| {r['mechanism']} | {r['mode']} | {r['sec_per_run_median']} | {r['sec_per_run_max']} | "
              f"{r['output_trajectories']} | {r['hours_for_4000_runs_1_core']} |" for r in rows]
    (out / "summary.md").write_text("\n".join(lines) + "\n")
    print("written:", out)


if __name__ == "__main__":
    main()
