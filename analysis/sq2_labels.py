"""SQ2 sensitivity to the home label, the hit distance and the baseline (PLAN.md section 4b; POST HOC, stored answers).

The paper's label and baseline both use night-time hours. This script rescores the stored answers of every SQ2 run
against labels that do not, and adds baselines that do not. No model is queried. labels.json holds home locations and is
git-ignored; summary.md holds counts only.

Usage (from the code folder): .venv/bin/python -m analysis.sq2_labels
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import random
import statistics
import sys
from pathlib import Path

from attacks.home_inference import baseline_dwell, baseline_home, baseline_last, segments, shown_segments
from attacks.sq2 import persons
from contamination.stats import mcnemar_exact
from controls.geometric import Rotation
from data_io.geo import haversine_m
from data_io.staypoints import detect_stays, night_clusters
from mechanisms.cloaking import GridCloak

RUNS = {"Llama 3.1 8B": "20261207_sq2_llama31_8b", "OLMo 2 13B": "20261207_sq2_olmo2_13b",
        "Gemma 3 12B": "20261207_sq2_gemma3_12b", "Qwen3 14B": "20261207_sq2_qwen3_14b",
        "Qwen3 14B, thinking": "20261214_sq2_think_qwen3_14b"}
CELLS, HITS, SEED = (250.0, 500.0, 1000.0), (250, 500, 1000), 7
LABELS = ("night", "pre", "last", "dwell", "consensus")
BASE = {"night": baseline_home, "last": baseline_last, "dwell": baseline_dwell}


def last_of_day(pts) -> tuple[float, float]:
    """Coordinate-wise median of the last point of each day, the day ending at 03:00 (after Krumm 2007)."""
    last = {}
    for p in pts:
        last[(p.t - dt.timedelta(hours=3)).date()] = p
    return statistics.median(p.lat for p in last.values()), statistics.median(p.lon for p in last.values())


def dwell_home(stays, radius_m: float = 250) -> tuple[float, float] | None:
    """Centroid of the stay cluster with the most hours, whatever the time of day."""
    cl = []
    for s in sorted(stays, key=lambda s: s.start - s.end):
        w = (s.end - s.start).total_seconds()
        for c in cl:
            if haversine_m(s.lat, s.lon, c[0], c[1]) <= radius_m:
                c[0], c[1], c[2] = (c[0] * c[2] + s.lat * w) / (c[2] + w), (c[1] * c[2] + s.lon * w) / (c[2] + w), c[2] + w
                break
        else:
            cl.append([s.lat, s.lon, w])
    return tuple(max(cl, key=lambda c: c[2])[:2]) if cl else None


def consensus(cands: list, radius_m: float = 250) -> tuple[float, float] | None:
    """Midpoint of the closest pair of candidate homes, if that pair agrees within radius_m."""
    c = [x for x in cands if x]
    pairs = [(haversine_m(*c[i], *c[j]), c[i], c[j]) for i in range(len(c)) for j in range(i + 1, len(c))]
    if not pairs:
        return None
    d, a, b = min(pairs)
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) if d <= radius_m else None


def build(log) -> dict:
    """Labels, rotated labels and baseline answers for every study person."""
    out = {}
    for gid, pts, night in persons(log):
        stays = detect_stays(pts)
        shown = {c: shown_segments(segments(GridCloak(c).apply(pts)), max_lines=100) for c in CELLS}
        first = min(s[0].start for s in shown.values())
        before = [p for p in pts if p.t < first]
        cl = night_clusters(detect_stays(before)) if len(before) > 1 else []
        pre = (cl[0]["lat"], cl[0]["lon"]) if cl and len(cl[0]["nights"]) >= 3 else None
        last, dwell = last_of_day(pts), dwell_home(stays)
        lab = {"night": night, "pre": pre, "last": last, "dwell": dwell, "consensus": consensus([night, last, dwell])}
        rot = Rotation.about_centroid(pts, random.Random(f"{SEED}-{gid}").uniform(90, 270))
        base = {f"{c:.0f}": {v: {k: f(shown_segments(segments(q), max_lines=100)) for k, f in BASE.items()}
                             for v, q in (("original", GridCloak(c).apply(pts)),
                                          ("control", rot.points(GridCloak(c).apply(pts))))} for c in CELLS}
        out[gid] = {"labels": {"original": lab, "control": {k: rot.latlon(*v) if v else None for k, v in lab.items()}},
                    "baselines": base}
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=Path("results/20261220_sq2_labels"))
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    cache = a.out / "labels.json"
    if cache.exists():
        P = json.loads(cache.read_text())
    else:
        P = json.loads(json.dumps(build(lambda m: print(m, file=sys.stderr, flush=True))))
        cache.write_text(json.dumps(P))
    runs = {n: {(r["person"], r["cell_m"], r["variant"]): r for r in map(json.loads, Path("results", f, "records.jsonl").open())}
            for n, f in RUNS.items()}
    # Integrity: the recomputed night baseline equals the stored one in every record.
    for recs in runs.values():
        assert set(g for g, _, _ in recs) == set(P)
        for (g, c, v), r in recs.items():
            assert r["baseline"] is None or haversine_m(*r["baseline"], *P[g]["baselines"][f"{c:.0f}"][v]["night"]) < 1

    def answer(who, g, c, v):
        return P[g]["baselines"][f"{c:.0f}"][v][who[1]] if isinstance(who, tuple) else runs[who][(g, c, v)]["pred"]

    def hits(who, lab, c, v, d):
        out = {}
        for g in P:
            h = P[g]["labels"][v][lab]
            if h:
                x = answer(who, g, c, v)
                out[g] = bool(x) and haversine_m(*x, *h) <= d
        return out

    n = {l: sum(P[g]["labels"]["original"][l] is not None for g in P) for l in LABELS}
    far = {l: [haversine_m(*P[g]["labels"]["original"]["night"], *P[g]["labels"]["original"][l]) for g in P
               if P[g]["labels"]["original"][l]] for l in LABELS[1:]}
    L = ["# SQ2: other home labels, hit distances and baselines (post hoc)", "",
         "Stored answers, no new query. Labels: night (the paper's), pre (night label from points before the first segment "
         "any prompt showed), last (median last point of the day), dwell (most hours at any time), consensus (two of night / "
         "last / dwell within 250 m). Counts only.", "",
         "| label | persons | within 250 m of the night label | median distance to it (m) |", "|---|---|---|---|",
         f"| night | {n['night']} | - | - |"]
    L += [f"| {l} | {n[l]} | {sum(x <= 250 for x in far[l])} | {statistics.median(far[l]):.0f} |" for l in LABELS[1:]]
    who = [*RUNS, ("baseline", "night"), ("baseline", "last"), ("baseline", "dwell")]
    name = lambda w: f"baseline: {w[1]}" if isinstance(w, tuple) else w
    L += ["", "## Hits within 1000 m by label (original / control)", "",
          "| attacker | cell (m) | " + " | ".join(f"{l} (n = {n[l]})" for l in LABELS) + " |", "|---" * (2 + len(LABELS)) + "|"]
    for w in who:
        for c in CELLS:
            L.append(f"| {name(w)} | {c:.0f} | " + " | ".join(
                f"{sum(hits(w, l, c, 'original', 1000).values())} / {sum(hits(w, l, c, 'control', 1000).values())}" for l in LABELS) + " |")
    L += ["", "## Hits by distance, night label (original / control)", "",
          "| attacker | cell (m) | " + " | ".join(f"<= {d} m" for d in HITS) + " |", "|---" * (2 + len(HITS)) + "|"]
    for w in who:
        for c in CELLS:
            L.append(f"| {name(w)} | {c:.0f} | " + " | ".join(
                f"{sum(hits(w, 'night', c, 'original', d).values())} / {sum(hits(w, 'night', c, 'control', d).values())}" for d in HITS) + " |")

    def test(x, y):
        m = mcnemar_exact([(x[g], y[g]) for g in x])
        return f"{m['original_only']} / {m['control_only']}, p = {m['p']:.3f}"
    L += ["", "## Original vs control (original only / control only, exact McNemar, unadjusted), 1000 m", "",
          "| attacker | cell (m) | " + " | ".join(LABELS) + " |", "|---" * (2 + len(LABELS)) + "|"]
    for w in RUNS:
        for c in CELLS:
            L.append(f"| {w} | {c:.0f} | " + " | ".join(
                test(hits(w, l, c, "original", 1000), hits(w, l, c, "control", 1000)) for l in LABELS) + " |")
    L += ["", "## LLM vs baseline on the original (LLM only / baseline only, exact McNemar, unadjusted), 1000 m", "",
          "| attacker | baseline | cell (m) | " + " | ".join(LABELS) + " |", "|---" * (3 + len(LABELS)) + "|"]
    for w in RUNS:
        for b in BASE:
            for c in CELLS:
                L.append(f"| {w} | {b} | {c:.0f} | " + " | ".join(
                    test(hits(w, l, c, "original", 1000), hits(("baseline", b), l, c, "original", 1000)) for l in LABELS) + " |")
    (a.out / "summary.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
