"""SQ3 audit 2, border audit (design registered in PLAN.md section 4 on 2026-12-18, before this run).

36 settings: AdaTrace, PrivTrace, LDPTrace x neighbours N1 (margin canary) / N2 (natural outlier) x borders
released / public x 3 eps. N = 1000 threshold runs + 1000 main runs per input. Output size fixed to 1506.
Score = share of output points outside the bbox of the negative input. Results are appended per setting
(resumable); only scores, counts and bounds are written, no coordinates of D.

Usage: OMP_NUM_THREADS=1 python -m audit.sq3b_run [--out results/<dir>] [--n 1000] [--jobs 12] [--smoke]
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
from audit.pairs import OutsideBox, PublicGrid, bbox, interior_index, margin_canary, outlier_index
from mechanisms.dp import adatrace, ldptrace, privtrace
from mechanisms.dp.data import Traj, public_bounds_km, sample_dataset

D_PERSONS, D_SEED = 20, 3
EPS = {"LDPTrace": (0.5, 1.0, 1.5), "AdaTrace": (0.5, 1.0, 2.0), "PrivTrace": (0.5, 1.0, 2.0)}
BORDERS = ("released", "public")
NEIGHBOURS = ("N1", "N2")
MECHS = ("LDPTrace", "AdaTrace", "PrivTrace")


def settings():
    return [(m, n, b, e) for m in MECHS for n in NEIGHBOURS for b in BORDERS for e in EPS[m]]


def setting_id(s):
    return f"{s[0]}|{s[1]}|{s[2]}|{s[3]}"


def inputs(D, c, i_out, i_in):
    """(neg, pos) per mechanism family and neighbour, as registered."""
    t_out, t_in = D[i_out], D[i_in]
    D_wo_out = [t for j, t in enumerate(D) if j != i_out]
    D_c_for_in = [c if j == i_in else t for j, t in enumerate(D)]
    D_in_for_out = [Traj(t_in.person, t_in.xy.copy()) if j == i_out else t for j, t in enumerate(D)]
    return {("central", "N1"): (list(D), list(D) + [c]),
            ("central", "N2"): (D_wo_out, list(D)),
            ("ldp", "N1"): (list(D), D_c_for_in),
            ("ldp", "N2"): (D_in_for_out, list(D))}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    ap.add_argument("--n", type=int, default=1000)
    ap.add_argument("--jobs", type=int, default=12)
    ap.add_argument("--smoke", action="store_true", help="other persons, few runs, for a pipeline check only")
    ap.add_argument("--only", default=None, help="substring filter on setting ids")
    a = ap.parse_args(argv)
    out = pathlib.Path(a.out or f"results/{dt.date.today():%Y%m%d}_sq3b_border_audit")
    out.mkdir(parents=True, exist_ok=True)
    (out / "scores").mkdir(exist_ok=True)

    D = sample_dataset(D_PERSONS, seed=D_SEED)
    if a.smoke:
        D = sample_dataset(D_PERSONS, seed=99, exclude={t.person for t in D})
    pg = PublicGrid.beijing()
    pb = public_bounds_km()
    c, side = margin_canary(D, pg)
    i_out, i_in = outlier_index(D), interior_index(D)
    assert i_out != i_in
    pairs = inputs(D, c, i_out, i_in)
    n_out = len(D)
    lvl_b = bonferroni_level(len(settings()))
    full = bbox(D)
    area = lambda bx: (bx[2] - bx[0]) * (bx[3] - bx[1])
    design = {"created": dt.datetime.now().isoformat(timespec="seconds"), "smoke": a.smoke, "n": a.n,
              "D": {"persons": sorted({t.person for t in D}), "trajectories": len(D),
                    "points": int(sum(len(t.xy) for t in D))},
              "public_grid": [pg.x0, pg.y0, pg.x1, pg.y1, pg.g], "canary_side": side, "canary_points": len(c.xy),
              "outlier": {"index": i_out, "person": D[i_out].person, "points": len(D[i_out].xy),
                          "bbox_area_after_removal": area(bbox(pairs[("central", "N2")][0])) / area(full)},
              "interior": {"index": i_in, "person": D[i_in].person, "points": len(D[i_in].xy)},
              "n_out": n_out, "settings": len(settings()), "bonferroni_level_per_rate": lvl_b,
              "ceiling": ceiling(a.n), "ceiling_bonferroni": ceiling(a.n, lvl_b)}
    (out / "design.json").write_text(json.dumps(design, indent=1, default=str))
    print(json.dumps({k: design[k] for k in ("canary_side", "outlier", "interior", "n_out", "ceiling",
                                             "ceiling_bonferroni")}), flush=True)

    res_file = out / "results.jsonl"
    done = set()
    if res_file.exists():
        done = {json.loads(l)["id"] for l in res_file.read_text().splitlines() if l.strip()}

    for s in settings():
        sid = setting_id(s)
        if sid in done or (a.only and a.only not in sid):
            continue
        mech_name, nb, border, eps = s
        bounds = None if border == "released" else pb
        fam = "ldp" if mech_name == "LDPTrace" else "central"
        d_neg, d_pos = pairs[(fam, nb)]
        score = OutsideBox(bbox(d_neg))
        if mech_name == "AdaTrace":
            mech = adatrace.Batch(bounds, n_out)
        elif mech_name == "PrivTrace":
            mech = functools.partial(privtrace.run, bounds=bounds, n_out=n_out)
        else:
            mech = functools.partial(ldptrace.run, bounds=bounds, n_out=n_out)
        seed = zlib.crc32(("B|" + sid).encode())
        t0 = time.time()
        r = audit(mech, score, d_neg, d_pos, eps, a.n, a.n, seed=seed, n_jobs=a.jobs, return_scores=True)
        b = r.bound
        bb = eps_lower_bound(b["fp"], b["n_neg"], b["fn"], b["n_pos"], lvl_b)
        sc = r.scores
        row = {"id": sid, "mechanism": mech_name, "neighbour": nb, "border": border, "eps": eps,
               **{k: b[k] for k in ("fp", "fn", "n_neg", "n_pos", "fpr_up", "fnr_up", "eps_lb")},
               "tau": r.tau, "eps_lb_bonferroni": bb["eps_lb"], "violation": bb["eps_lb"] > eps,
               "share_nonzero_main_neg": float(np.mean(sc["main_neg"] > 0)),
               "share_nonzero_main_pos": float(np.mean(sc["main_pos"] > 0)),
               "seed": seed, "minutes": round((time.time() - t0) / 60, 1)}
        np.savez_compressed(out / "scores" / f"{sid.replace('|', '_')}.npz", **sc)
        with res_file.open("a") as fh:
            fh.write(json.dumps(row) + "\n")
        print(json.dumps(row), flush=True)
    write_summary(out)


def write_summary(out: pathlib.Path):
    rows = [json.loads(l) for l in (out / "results.jsonl").read_text().splitlines() if l.strip()]
    d = json.loads((out / "design.json").read_text())
    L = [f"# SQ3 audit 2, border audit{' (SMOKE: other persons, pipeline check only)' if d['smoke'] else ''}", "",
         f"D: {len(d['D']['persons'])} persons, {d['D']['trajectories']} trajectories; N = {d['n']} threshold + "
         f"{d['n']} main runs per input; output size fixed to {d['n_out']}.",
         f"N1: margin canary on the {d['canary_side']} side ({d['canary_points']} points, outside bbox(D), inside the "
         f"public box). N2: outlier trajectory {d['outlier']['index']} ({d['outlier']['person']}, "
         f"{d['outlier']['points']} points; bbox area after removal {d['outlier']['bbox_area_after_removal']:.3f}). "
         f"LDPTrace t_in: trajectory {d['interior']['index']} ({d['interior']['person']}).",
         f"Score: share of output points outside bbox(negative input). Ceiling eps_LB {d['ceiling']:.2f} (95%), "
         f"{d['ceiling_bonferroni']:.2f} (Bonferroni over {d['settings']} settings).", "",
         "| mechanism | neighbour | border | eps | fp / N | fn / N | score>0 neg / pos | eps_LB (95%) | "
         "eps_LB (Bonferroni) | violation | min |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['mechanism']} | {r['neighbour']} | {r['border']} | {r['eps']} | {r['fp']} / {r['n_neg']} | "
                 f"{r['fn']} / {r['n_pos']} | {r['share_nonzero_main_neg']:.3f} / {r['share_nonzero_main_pos']:.3f} | "
                 f"{r['eps_lb']:.3f} | {r['eps_lb_bonferroni']:.3f} | {r['violation']} | {r['minutes']} |")
    (out / "summary.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
