"""SQ3 confirmatory audit (design registered in PLAN.md section 4 on 2026-12-16, before this run).

30 settings: LDPTrace (local) 3 eps x 2 borders; AdaTrace and PrivTrace 3 eps x 2 borders x 2 neighbour levels.
N = 1000 threshold runs + 1000 main runs per input. Output size fixed to |D| on both inputs. Results are appended
per setting (resumable); only scores, counts and bounds are written, no coordinates of D.

Usage: OMP_NUM_THREADS=1 python -m audit.sq3_run [--out results/<dir>] [--n 1000] [--jobs 12] [--smoke]
"""
from __future__ import annotations

import argparse
import datetime as dt
import functools
import json
import pathlib
import time
import zlib

import numpy as np

from audit.bounds import bonferroni_level, ceiling, eps_lower_bound
from audit.harness import audit
from audit.pairs import PublicGrid, canary, ldp_pair, removed_person, share_in
from mechanisms.dp import adatrace, ldptrace, privtrace
from mechanisms.dp.data import public_bounds_km, sample_dataset

D_PERSONS, D_SEED = 20, 3
EPS = {"LDPTrace": (0.5, 1.0, 1.5), "AdaTrace": (0.5, 1.0, 2.0), "PrivTrace": (0.5, 1.0, 2.0)}
BORDERS = ("released", "public")


def ldp_mech(data, eps, seed):
    traj, bounds, max_len = data
    return ldptrace.user_report(traj, eps, seed, ldptrace.make_grid(bounds), max_len)


def gm_bounds(gm):
    return (gm.min_x, gm.min_y, gm.max_x, gm.max_y)


def settings():
    out = []
    for e in EPS["LDPTrace"]:
        for b in BORDERS:
            out.append(("LDPTrace", b, "local", e))
    for m in ("AdaTrace", "PrivTrace"):
        for lvl in ("trajectory", "user"):
            for b in BORDERS:
                for e in EPS[m]:
                    out.append((m, b, lvl, e))
    return out


def setting_id(s):
    return f"{s[0]}|{s[1]}|{s[2]}|{s[3]}"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    ap.add_argument("--n", type=int, default=1000)
    ap.add_argument("--jobs", type=int, default=12)
    ap.add_argument("--smoke", action="store_true", help="other persons, few runs, for a pipeline check only")
    ap.add_argument("--only", default=None, help="substring filter on setting ids")
    a = ap.parse_args(argv)
    out = pathlib.Path(a.out or f"results/{dt.date.today():%Y%m%d}_sq3_audit")
    out.mkdir(parents=True, exist_ok=True)
    (out / "scores").mkdir(exist_ok=True)

    D = sample_dataset(D_PERSONS, seed=D_SEED)
    if a.smoke:
        D = sample_dataset(D_PERSONS, seed=99, exclude={t.person for t in D})
    pg = PublicGrid.beijing()
    pb = public_bounds_km()
    c, c_cell = canary(D, pg)
    person, p_cells, k = removed_person(D, pg)
    D_minus = [t for t in D if t.person != person]
    n_out = len(D)
    ldp = {b: ldp_pair(D, c, b) for b in BORDERS}
    all_settings = [s for s in settings() if a.only is None or a.only in setting_id(s)]
    lvl_b = bonferroni_level(len(settings()))
    design = {"created": dt.datetime.now().isoformat(timespec="seconds"), "smoke": a.smoke, "n": a.n,
              "D": {"persons": sorted({t.person for t in D}), "trajectories": len(D),
                    "points": int(sum(len(t.xy) for t in D))},
              "public_grid": [pg.x0, pg.y0, pg.x1, pg.y1, pg.g], "canary_cell": c_cell,
              "canary_points": len(c.xy), "removed_person": person, "removed_k": k, "removed_cells": p_cells,
              "n_out": n_out, "settings": len(settings()), "bonferroni_level_per_rate": lvl_b,
              "ceiling": ceiling(a.n), "ceiling_bonferroni": ceiling(a.n, lvl_b),
              "ldptrace": {b: {"t_person": v["t"].person, "t_points": len(v["t"].xy), "grid_cells": v["cells"],
                               "max_len": v["max_len"], "pos_idx": v["score"].pos, "neg_idx": v["score"].neg}
                           for b, v in ldp.items()}}
    (out / "design.json").write_text(json.dumps(design, indent=1, default=str))
    print(json.dumps({k_: design[k_] for k_ in ("canary_cell", "removed_person", "removed_k", "removed_cells",
                                                 "n_out", "ceiling", "ceiling_bonferroni")}), flush=True)

    done = set()
    res_file = out / "results.jsonl"
    if res_file.exists():
        done = {json.loads(l)["id"] for l in res_file.read_text().splitlines() if l.strip()}

    for s in all_settings:
        sid = setting_id(s)
        if sid in done:
            continue
        mech_name, border, level, eps = s
        bounds = None if border == "released" else pb
        jobs = a.jobs
        if mech_name == "LDPTrace":
            v = ldp[border]
            d_neg = (v["t"], gm_bounds(v["grid_neg"]), v["max_len"])
            d_pos = (c, gm_bounds(v["grid_pos"]), v["max_len"])
            mech, score, jobs = ldp_mech, v["score"], 1
        else:
            if level == "trajectory":
                d_neg, d_pos, rects = D, list(D) + [c], [pg.rect(c_cell)]
            else:
                d_neg, d_pos, rects = D_minus, D, [pg.rect(x) for x in p_cells]
            score = share_in(rects)
            mech = (adatrace.Batch(bounds, n_out) if mech_name == "AdaTrace"
                    else functools.partial(privtrace.run, bounds=bounds, n_out=n_out))
        seed = zlib.crc32(sid.encode())
        t0 = time.time()
        r = audit(mech, score, d_neg, d_pos, eps, a.n, a.n, seed=seed, n_jobs=jobs, return_scores=True)
        b = r.bound
        bb = eps_lower_bound(b["fp"], b["n_neg"], b["fn"], b["n_pos"], lvl_b)
        row = {"id": sid, "mechanism": mech_name, "border": border, "level": level, "eps": eps,
               **{k_: b[k_] for k_ in ("fp", "fn", "n_neg", "n_pos", "fpr_up", "fnr_up", "eps_lb")},
               "tau": r.tau, "eps_lb_bonferroni": bb["eps_lb"],
               "violation": bb["eps_lb"] > eps if level != "user" else None,
               "user_lb_above_eps": (bb["eps_lb"] > eps) if level == "user" else None,
               "k": k if level == "user" else None, "seed": seed, "minutes": round((time.time() - t0) / 60, 1)}
        np.savez_compressed(out / "scores" / f"{sid.replace('|', '_')}.npz", **r.scores)
        with res_file.open("a") as fh:
            fh.write(json.dumps(row) + "\n")
        print(json.dumps(row), flush=True)
    write_summary(out)


def write_summary(out: pathlib.Path):
    rows = [json.loads(l) for l in (out / "results.jsonl").read_text().splitlines() if l.strip()]
    design = json.loads((out / "design.json").read_text())
    L = [f"# SQ3 audit{' (SMOKE: other persons, pipeline check only)' if design['smoke'] else ''}", "",
         f"D: {design['D']['persons'].__len__()} persons, {design['D']['trajectories']} trajectories; N = {design['n']} "
         f"threshold + {design['n']} main runs per input; output size fixed to {design['n_out']}.",
         f"Canary cell {design['canary_cell']} ({design['canary_points']} points); removed person "
         f"{design['removed_person']} (k = {design['removed_k']} trajectories, cells {design['removed_cells']}).",
         f"Ceiling eps_LB {design['ceiling']:.2f} (95% per setting), {design['ceiling_bonferroni']:.2f} "
         f"(Bonferroni over {design['settings']} settings).", "",
         "| mechanism | border | level | eps | fp / N | fn / N | eps_LB (95%) | eps_LB (Bonferroni) | violation | min |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        v = r["violation"] if r["level"] != "user" else f"user-level > eps: {r['user_lb_above_eps']} (k eps = {r['k'] * r['eps']:g})"
        L.append(f"| {r['mechanism']} | {r['border']} | {r['level']} | {r['eps']} | {r['fp']} / {r['n_neg']} | "
                 f"{r['fn']} / {r['n_pos']} | {r['eps_lb']:.3f} | {r['eps_lb_bonferroni']:.3f} | {v} | {r['minutes']} |")
    (out / "summary.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
