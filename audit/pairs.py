"""SQ3 neighbouring inputs and scores (registered in PLAN.md section 4 before the confirmatory run).

All choices are deterministic functions of D and of the public 6 x 6 grid over the Beijing box (the cell count is
the default of AdaTrace and LDPTrace); no mechanism output is used.

Trajectory level: the canary c is a straight east-west line of CANARY_POINTS points through the centre of the empty
public cell farthest from every point of D, spanning the middle 80% of the cell. Positive input D' = D + {c},
negative input D. Score = share of output points inside the canary cell.

User level: the removed person is the one with the most points in public cells that no other person of D visits.
Positive input D (person kept), negative input D minus the person's trajectories. Score = share of output points
inside those exclusive cells.

LDPTrace (local): the user holds either a trajectory t of D (negative) or c (positive). t is the trajectory of D with
the same number of grid cells as c on the grid of each mode, whose cells avoid c's, with the most points (so both
send the same number of reports). Score = set bits at c's report indices minus set bits at t's report indices
(start, end and transition vectors; the length report is identical in distribution and left out).
"""
from __future__ import annotations

import math
from collections import Counter, defaultdict
from dataclasses import dataclass

import numpy as np

from mechanisms.dp.data import Traj, public_bounds_km

G = 6
CANARY_POINTS = 39  # median points per trajectory of D (38.5), rounded up


@dataclass(frozen=True)
class PublicGrid:
    x0: float
    y0: float
    x1: float
    y1: float
    g: int = G

    @classmethod
    def beijing(cls):
        return cls(*public_bounds_km())

    @property
    def cw(self):
        return (self.x1 - self.x0) / self.g

    @property
    def chh(self):
        return (self.y1 - self.y0) / self.g

    def cell(self, x, y):
        i = int(min(self.g - 1, max(0, (x - self.x0) // self.cw)))
        j = int(min(self.g - 1, max(0, (y - self.y0) // self.chh)))
        return i, j

    def rect(self, c):
        i, j = c
        return (self.x0 + i * self.cw, self.y0 + j * self.chh, self.x0 + (i + 1) * self.cw, self.y0 + (j + 1) * self.chh)


def occupancy(D, pg: PublicGrid) -> Counter:
    return Counter(pg.cell(x, y) for t in D for x, y in t.xy)


def canary(D, pg: PublicGrid) -> tuple[Traj, tuple[int, int]]:
    P = np.vstack([t.xy for t in D])
    occ = occupancy(D, pg)
    best, best_d = None, -1.0
    for i in range(pg.g):
        for j in range(pg.g):
            if (i, j) in occ:
                continue
            x0, y0, x1, y1 = pg.rect((i, j))
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            d = float(np.min(np.hypot(P[:, 0] - cx, P[:, 1] - cy)))
            if d > best_d:
                best, best_d = (i, j), d
    x0, y0, x1, y1 = pg.rect(best)
    xs = np.linspace(x0 + 0.1 * (x1 - x0), x1 - 0.1 * (x1 - x0), CANARY_POINTS)
    xy = np.column_stack([xs, np.full(CANARY_POINTS, (y0 + y1) / 2)])
    return Traj("canary", xy), best


def removed_person(D, pg: PublicGrid) -> tuple[str, list[tuple[int, int]], int]:
    per = defaultdict(Counter)
    for t in D:
        for x, y in t.xy:
            per[t.person][pg.cell(x, y)] += 1
    best = None
    for p in sorted(per):
        excl = {c: n for c, n in per[p].items() if all(per[o][c] == 0 for o in per if o != p)}
        tot = sum(excl.values())
        if excl and (best is None or tot > best[2]):
            best = (p, sorted(excl), tot)
    p, cells, _ = best
    k = sum(t.person == p for t in D)
    return p, cells, k


def share_in(rects):
    """Score: share of all output points inside any of the rectangles (0 for an empty output)."""
    return _Score([tuple(r) for r in rects])


class _Score:
    """Picklable share-in-rectangles score."""

    def __init__(self, rects):
        self.rects = rects

    def __call__(self, output) -> float:
        pts = [np.asarray(t, dtype=float).reshape(-1, 2) for t in output if len(t)]
        if not pts:
            return 0.0
        P = np.vstack(pts)
        inside = np.zeros(len(P), dtype=bool)
        for x0, y0, x1, y1 in self.rects:
            inside |= (P[:, 0] >= x0) & (P[:, 0] < x1) & (P[:, 1] >= y0) & (P[:, 1] < y1)
        return float(inside.mean())


# ---------------- LDPTrace (local) ----------------

def ldp_indices(cells: list, grid_map) -> dict:
    """Report indices of a grid trajectory, as update_markov_prob maps them."""
    from mechanisms.dp import ldptrace

    ns = ldptrace._namespace()
    mf = ns["map_func"]
    idx = {"start": {mf.grid_index_map_func(cells[0], grid_map)}, "end": {mf.grid_index_map_func(cells[-1], grid_map)},
           "transitions": set()}
    for a, b in zip(cells[:-1], cells[1:]):
        idx["transitions"].add(mf.adjacent_pair_grid_map_func((a, b), grid_map))
    return idx


class LDPScore:
    def __init__(self, pos_idx: dict, neg_idx: dict):
        self.pos = {k: sorted(v - neg_idx[k]) for k, v in pos_idx.items()}
        self.neg = {k: sorted(v - pos_idx[k]) for k, v in neg_idx.items()}

    def __call__(self, report: dict) -> float:
        return float(sum(report[k][self.pos[k]].sum() for k in self.pos) - sum(report[k][self.neg[k]].sum() for k in self.neg))


def ldp_pair(D, c: Traj, bounds_mode: str, max_len_q: float = 0.9):
    """Grid, max_len, negative trajectory t and score for the LDPTrace audit in one border mode."""
    from mechanisms.dp import ldptrace

    ns = ldptrace._namespace()

    def gridmap(trajs):
        if bounds_mode == "public":
            return ldptrace.make_grid(public_bounds_km())
        return ldptrace._grid_map(ldptrace._raw(trajs), None, ldptrace.DEFAULTS["grid_num"])

    def cells(traj, gm):
        ns["grid_map"] = gm
        return ns["convert_raw_to_grid"](ldptrace._raw([traj]))[0]

    mins = np.array([t.xy.min(0) for t in D])
    maxs = np.array([t.xy.max(0) for t in D])
    cmin, cmax = c.xy.min(0), c.xy.max(0)
    gm_neg = gridmap(D)
    c_cells = cells(c, gridmap(list(D) + [c]))
    cands = []
    for i, t in enumerate(D):
        if bounds_mode == "public":
            gm_pos = gm_neg
        else:  # border of (D without t) + c, as dataset_stats would compute it
            lo = np.minimum(np.delete(mins, i, 0).min(0), cmin)
            hi = np.maximum(np.delete(maxs, i, 0).max(0), cmax)
            gm_pos = ldptrace.make_grid((lo[0], lo[1], hi[0], hi[1]))
        cc = cells(c, gm_pos)
        tc = cells(t, gm_neg)
        if len(tc) == len(cc) and not {g.index for g in tc} & {g.index for g in cc}:
            cands.append((len(t.xy), -i, t, gm_pos, tc, cc))
    assert cands, "no trajectory of D matches the canary's grid length"
    _, _, t, gm_pos, tc, cc = max(cands, key=lambda z: (z[0], z[1]))
    lens = [len(cells(u, gm_neg)) for u in D]
    max_len = int(math.ceil(np.quantile(lens, max_len_q)))
    max_len = max(max_len, len(cc))
    score = LDPScore(ldp_indices(cc, gm_pos), ldp_indices(tc, gm_neg))
    return {"t": t, "grid_neg": gm_neg, "grid_pos": gm_pos, "max_len": max_len, "score": score,
            "cells": len(cc), "c_cells": c_cells}


# ---------------- Audit 2: border audit (registered in PLAN.md on 2026-12-18) ----------------

def bbox(trajs) -> tuple[float, float, float, float]:
    P = np.vstack([t.xy for t in trajs])
    lo, hi = P.min(0), P.max(0)
    return float(lo[0]), float(lo[1]), float(hi[0]), float(hi[1])


def margin_canary(D, pg: PublicGrid) -> tuple[Traj, str]:
    """N1: a CANARY_POINTS-point line across the widest margin between bbox(D) and the public box, over the middle
    80% of the margin's width, through the public row (column) centre farthest from every point of D."""
    P = np.vstack([t.xy for t in D])
    bx0, by0, bx1, by1 = bbox(D)
    margins = {"west": (pg.x0, bx0), "east": (bx1, pg.x1), "south": (pg.y0, by0), "north": (by1, pg.y1)}
    side = max(margins, key=lambda s: (margins[s][1] - margins[s][0], -list(margins).index(s)))
    a, b = margins[side]
    w = b - a
    assert w > 0, "bbox(D) touches the public box on every side"
    along = np.linspace(a + 0.1 * w, b - 0.1 * w, CANARY_POINTS)
    mid = (a + b) / 2
    if side in ("west", "east"):
        cands = [pg.y0 + (j + 0.5) * pg.chh for j in range(pg.g)]
        best = max(cands, key=lambda y: float(np.min(np.hypot(P[:, 0] - mid, P[:, 1] - y))))
        xy = np.column_stack([along, np.full(CANARY_POINTS, best)])
    else:
        cands = [pg.x0 + (i + 0.5) * pg.cw for i in range(pg.g)]
        best = max(cands, key=lambda x: float(np.min(np.hypot(P[:, 0] - x, P[:, 1] - mid))))
        xy = np.column_stack([np.full(CANARY_POINTS, best), along])
    out_b = (xy[:, 0] < bx0) | (xy[:, 0] > bx1) | (xy[:, 1] < by0) | (xy[:, 1] > by1)
    in_p = (xy[:, 0] >= pg.x0) & (xy[:, 0] <= pg.x1) & (xy[:, 1] >= pg.y0) & (xy[:, 1] <= pg.y1)
    assert out_b.all() and in_p.all(), "margin canary must lie inside the public box and outside bbox(D)"
    return Traj("canary", xy), side


def _bbox_after_removal(D):
    mins = np.array([t.xy.min(0) for t in D])
    maxs = np.array([t.xy.max(0) for t in D])
    for i in range(len(D)):
        lo = np.delete(mins, i, 0).min(0)
        hi = np.delete(maxs, i, 0).max(0)
        yield i, float(np.prod(hi - lo))


def outlier_index(D) -> int:
    """N2: index of the trajectory whose removal shrinks the area of bbox(D) the most (ties -> lowest index)."""
    return min(_bbox_after_removal(D), key=lambda z: (z[1], z[0]))[0]


def interior_index(D) -> int:
    """t_in: the trajectory with the most points among those whose removal leaves bbox(D) unchanged."""
    full = bbox(D)
    area = (full[2] - full[0]) * (full[3] - full[1])
    keep = [i for i, a in _bbox_after_removal(D) if a >= area * (1 - 1e-12)]
    return max(keep, key=lambda i: (len(D[i].xy), -i))


class OutsideBox:
    """Picklable score: share of output points strictly outside the box (0 for an empty output)."""

    def __init__(self, box):
        self.box = tuple(float(v) for v in box)

    def __call__(self, output) -> float:
        pts = [np.asarray(t, dtype=float).reshape(-1, 2) for t in output if len(t)]
        if not pts:
            return 0.0
        P = np.vstack(pts)
        x0, y0, x1, y1 = self.box
        return float(((P[:, 0] < x0) | (P[:, 0] > x1) | (P[:, 1] < y0) | (P[:, 1] > y1)).mean())


class InStrip:
    """Picklable score (PLAN.md 4f): share of output points inside `outer` (closed) and strictly outside `inner`,
    i.e. in the strip between bbox(D_0) and bbox(D_1) that only the outlier trip covers (0 for an empty output)."""

    def __init__(self, inner, outer):
        self.inner = tuple(float(v) for v in inner)
        self.outer = tuple(float(v) for v in outer)

    def __call__(self, output) -> float:
        pts = [np.asarray(t, dtype=float).reshape(-1, 2) for t in output if len(t)]
        if not pts:
            return 0.0
        P = np.vstack(pts)
        x0, y0, x1, y1 = self.inner
        X0, Y0, X1, Y1 = self.outer
        out_inner = (P[:, 0] < x0) | (P[:, 0] > x1) | (P[:, 1] < y0) | (P[:, 1] > y1)
        in_outer = (P[:, 0] >= X0) & (P[:, 0] <= X1) & (P[:, 1] >= Y0) & (P[:, 1] <= Y1)
        return float((out_inner & in_outer).mean())
