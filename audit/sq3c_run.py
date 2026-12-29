"""SQ3 extension runs (registered in PLAN.md section 4b on 2026-12-20). Each arm is its own Bonferroni family:
  highn   D of audit 2, released border, LDPTrace and AdaTrace, N = 20000
  rep     second GeoLife D (20 persons disjoint from D), three mechanisms, released and public border, N = 1000
  tdrive  1500 T-Drive taxis, one day each, otherwise as rep
  tdrive600  PrivTrace on 600 T-Drive taxis (K = 13 as on GeoLife); replaces the PrivTrace settings of tdrive, which
             were too slow at K = 20 (amendment of 2026-12-21); keeps the Bonferroni level of the 18 T-Drive settings
  dpbox   D of audit 2, AdaTrace and PrivTrace with a border computed under DP, N = 1000 (rank 1% of |D|; superseded)
  dpbox2  as dpbox with the public target rank 10 (PLAN.md section 4c, registered 2026-12-27)
  attacks D of audit 2, AdaTrace with its attack defences on (attacksON = true), released border, N = 1000
          (PLAN.md section 4d, registered 2026-12-28)
  attackspub  as attacks with the public border (PLAN.md section 4e, registered 2026-12-28)
  strippub  D of audit 2, LDPTrace and AdaTrace, public border, score = share of points in the strip between
            bbox(D_0) and bbox(D_1) (PLAN.md section 4f, registered 2026-12-29)
Neighbour N2 throughout; the outside-bbox score of audit 2 except in strippub. Resumable; no coordinates are written.

Usage: OMP_NUM_THREADS=1 .venv/bin/python -m audit.sq3c_run --arm rep [--n 1000] [--jobs 12] [--plan]
"""
from __future__ import annotations

import argparse
import datetime as dt
import functools
import json
import time
import zlib
from pathlib import Path

import numpy as np

from audit.bounds import bonferroni_level, ceiling, eps_lower_bound
from audit.harness import audit
from audit.pairs import InStrip, OutsideBox, bbox, interior_index, outlier_index
from audit.sq3b_run import EPS, inputs
from mechanisms.dp import adatrace, adatrace_long, ldptrace, privtrace
from mechanisms.dp.data import public_bounds_km, sample_dataset, sample_tdrive
from mechanisms.dp.dp_bounds import DPBoxed, clip, dp_box, RANK, RANK_SHARE_V1, SHARE

ALL = ("LDPTrace", "AdaTrace", "PrivTrace")
ARMS = {"highn": {"mechs": ("LDPTrace", "AdaTrace"), "borders": ("released",), "n": 20000},
        "rep": {"mechs": ALL, "borders": ("released", "public"), "n": 1000},
        "tdrive": {"mechs": ALL, "borders": ("released", "public"), "n": 1000, "taxis": 1500},
        "tdrive600": {"mechs": ("PrivTrace",), "borders": ("released", "public"), "n": 1000, "taxis": 600, "family": 18},
        "dpbox": {"mechs": ("AdaTrace", "PrivTrace"), "borders": ("dpbox",), "n": 1000},
        "dpbox2": {"mechs": ("AdaTrace", "PrivTrace"), "borders": ("dpbox",), "n": 1000, "rank": RANK},
        "attacks": {"mechs": ("AdaTrace",), "borders": ("released",), "n": 1000, "attacks": True},
        "attackspub": {"mechs": ("AdaTrace",), "borders": ("public",), "n": 1000, "attacks": True},
        "strippub": {"mechs": ("LDPTrace", "AdaTrace"), "borders": ("public",), "n": 1000, "score": "strip"}}
N_THRESHOLD = 1000


def settings(arm: str) -> list[tuple]:
    a = ARMS[arm]
    return [(m, b, e) for m in a["mechs"] for b in a["borders"] for e in EPS[m]]


def dataset(arm: str):
    if "taxis" in ARMS[arm]:
        return sample_tdrive(ARMS[arm]["taxis"], seed=3)
    D = sample_dataset(20, seed=3)
    return sample_dataset(20, seed=11, exclude={t.person for t in D}) if arm == "rep" else D


def score_of(arm: str, neg, pos):
    """The registered score of an arm: outside bbox(D_0), or (strippub) inside the strip bbox(D_1) minus bbox(D_0)."""
    if ARMS[arm].get("score") == "strip":
        return InStrip(bbox(neg), bbox(pos))
    return OutsideBox(bbox(neg))


def rank_of(arm: str, n_out: int) -> float:
    return ARMS[arm].get("rank", RANK_SHARE_V1 * n_out)


def mechanism(name: str, border: str, n_out: int, rank: float | None = None, attacks: bool = False):
    pb = public_bounds_km()
    if border == "dpbox":
        return DPBoxed({"AdaTrace": adatrace_long.run, "PrivTrace": privtrace.run}[name], pb, n_out, rank)
    bounds = None if border == "released" else pb
    if name == "AdaTrace":
        return adatrace.Batch(bounds, n_out, attacks)
    return functools.partial({"LDPTrace": ldptrace.run, "PrivTrace": privtrace.run}[name], bounds=bounds, n_out=n_out)


def clipped_share(D, eps: float, rank: float, draws: int = 200) -> float:
    """Utility cost of the DP border: mean share of D's points moved by clipping."""
    rng, total = np.random.default_rng(0), sum(len(t.xy) for t in D)
    out = []
    for _ in range(draws):
        box = dp_box(D, SHARE * eps, public_bounds_km(), rank, rng)
        out.append(sum(int((c != t.xy).any(axis=1).sum()) for c, t in zip(clip(D, box), D)) / total)
    return float(np.mean(out))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--arm", required=True, choices=sorted(ARMS))
    ap.add_argument("--n", type=int, default=None, help="main runs per input (default: the registered N)")
    ap.add_argument("--n-threshold", type=int, default=N_THRESHOLD)
    ap.add_argument("--jobs", type=int, default=12)
    ap.add_argument("--only", default=None, help="substring filter on setting ids")
    ap.add_argument("--plan", action="store_true", help="print the design and exit")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args(argv)
    n, sets = a.n or ARMS[a.arm]["n"], settings(a.arm)
    D = dataset(a.arm)
    i_out, i_in = outlier_index(D), interior_index(D)
    pairs = inputs(D, None, i_out, i_in)  # N2 only; N1 needs a canary
    area = lambda b: (b[2] - b[0]) * (b[3] - b[1])
    lvl = bonferroni_level(ARMS[a.arm].get("family", len(sets)))
    design = {"arm": a.arm, "n": n, "n_threshold": a.n_threshold, "settings": len(sets), "n_out": len(D),
              "units": len({t.person for t in D}), "points": int(sum(len(t.xy) for t in D)),
              "outlier": {"index": i_out, "points": len(D[i_out].xy),
                          "bbox_area_after_removal": area(bbox(pairs[("central", "N2")][0])) / area(bbox(D))},
              "ceiling": ceiling(n), "ceiling_bonferroni": ceiling(n, lvl), "score": ARMS[a.arm].get("score", "outside")}
    if a.arm.startswith("dpbox"):
        design["rank"] = rank_of(a.arm, len(D))
        design["share_of_points_clipped"] = {str(e): clipped_share(D, e, design["rank"]) for e in EPS["AdaTrace"]}
    print(json.dumps(design, indent=1), flush=True)
    if a.plan:
        return 0
    out = a.out or Path(f"results/{dt.date.today():%Y%m%d}_sq3c_{a.arm}")
    (out / "scores").mkdir(parents=True, exist_ok=True)
    (out / "design.json").write_text(json.dumps(design, indent=1))
    if ARMS[a.arm].get("attacks"):  # runs stopped by the released defences (PLAN.md 4d amendment)
        import os
        os.environ["ADATRACE_STOPPED_LOG"] = str((out / "stopped.jsonl").resolve())
    res = out / "results.jsonl"
    done = {json.loads(x)["id"] for x in res.read_text().splitlines() if x.strip()} if res.exists() else set()
    for name, border, eps in sets:
        sid = f"{name}|N2|{border}|{eps}"
        if sid in done or (a.only and a.only not in sid):
            continue
        neg, pos = pairs[("ldp" if name == "LDPTrace" else "central", "N2")]
        seed, t0 = zlib.crc32(f"C|{a.arm}|{sid}".encode()), time.time()
        r = audit(mechanism(name, border, len(D), rank_of(a.arm, len(D)), ARMS[a.arm].get("attacks", False)), score_of(a.arm, neg, pos), neg, pos, eps, a.n_threshold, n, seed=seed,
                  n_jobs=a.jobs, return_scores=True)
        b = r.bound
        bb = eps_lower_bound(b["fp"], b["n_neg"], b["fn"], b["n_pos"], lvl)["eps_lb"]
        row = {"id": sid, "mechanism": name, "neighbour": "N2", "border": border, "eps": eps,
               **{k: b[k] for k in ("fp", "fn", "n_neg", "n_pos", "eps_lb")}, "tau": r.tau, "eps_lb_bonferroni": bb,
               "violation": bb > eps, "seed": seed, "minutes": round((time.time() - t0) / 60, 1)}
        np.savez_compressed(out / "scores" / f"{sid.replace('|', '_')}.npz", **r.scores)
        with res.open("a") as fh:
            fh.write(json.dumps(row) + "\n")
        print(json.dumps(row), flush=True)
    from audit.sq3_tables import markdown, rows_of
    (out / "summary.md").write_text(f"# SQ3 extension, arm {a.arm}\n\n" + markdown(out, rows_of(out)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
