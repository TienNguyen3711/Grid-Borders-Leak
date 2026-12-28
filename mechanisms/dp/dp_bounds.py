"""A grid border computed under eps-DP (PLAN.md section 4b, arm `dpbox`): the remedy for a data-dependent extent.

Each trajectory contributes one value per side (its own min or max), so adding or removing a trajectory changes every
rank by at most 1. Each side is drawn with the exponential mechanism over the public box with utility
-|#{values beyond y} - r| (sensitivity 1), i.e. density proportional to exp(eps_side * utility / 2). `r` must be public:
arm `dpbox2` (PLAN.md section 4c) uses the constant RANK = 10; the superseded arm `dpbox` used 1% of the output size,
which equals |D| and is private under add/remove. Central model only: the server sees the raw trajectories.
"""
from __future__ import annotations

import numpy as np

SHARE = 0.2   # part of eps spent on the border
RANK = 10           # target rank, a public constant (arm dpbox2)
RANK_SHARE_V1 = 0.01  # superseded arm dpbox: rank = this share of the output size (= |D|, not public)
INSET = 1e-3  # km; clipped points stay 1 m inside the box, so rounding in the input file cannot move them out of the grid


def _side(values: np.ndarray, lo: float, hi: float, rank: float, eps: float, rng) -> float:
    """A point y of [lo, hi] such that about `rank` of the values lie below it."""
    v = np.sort(np.clip(values, lo, hi))
    edges = np.concatenate([[lo], v, [hi]])
    width = np.diff(edges)                        # interval i has i values below it
    util = -np.abs(np.arange(len(width)) - rank)
    with np.errstate(divide="ignore"):
        logw = np.log(width) + eps * util / 2
    i = int(np.argmax(logw + rng.gumbel(size=len(logw))))  # exact draw from the normalised weights
    return float(rng.uniform(edges[i], edges[i + 1]))


def dp_box(trajs, eps_b: float, public, rank: float, rng) -> tuple[float, float, float, float]:
    x0, y0, x1, y1 = public
    lo = np.array([np.min(t.xy, axis=0) for t in trajs])
    hi = np.array([np.max(t.xy, axis=0) for t in trajs])
    e, r = eps_b / 4, rank
    bx0 = _side(lo[:, 0], x0, x1, r, e, rng)
    by0 = _side(lo[:, 1], y0, y1, r, e, rng)
    bx1 = -_side(-hi[:, 0], -x1, -x0, r, e, rng)  # mirrored: rank counted from the top
    by1 = -_side(-hi[:, 1], -y1, -y0, r, e, rng)
    # A degenerate box falls back to the public one (post-processing).
    if bx1 - bx0 < 1e-3 * (x1 - x0):
        bx0, bx1 = x0, x1
    if by1 - by0 < 1e-3 * (y1 - y0):
        by0, by1 = y0, y1
    return bx0, by0, bx1, by1


def clip(trajs, box) -> list[np.ndarray]:
    lo, hi = np.array(box[:2]), np.array(box[2:])
    return [np.clip(t.xy, lo, hi) for t in trajs]


class DPBoxed:
    """eps-DP as a whole if `run(dataset, eps, seed, bounds=, n_out=)` is eps-DP for fixed bounds: the box costs
    SHARE * eps, the mechanism gets the rest (sequential composition)."""

    def __init__(self, run, public, n_out: int, rank: float = RANK):
        self.run, self.public, self.n_out, self.rank = run, tuple(public), n_out, rank

    def __call__(self, dataset, eps: float, seed: int):
        rng = np.random.default_rng([seed, 4242])
        box = dp_box(dataset, SHARE * eps, self.public, self.rank, rng)
        inner = (box[0] + INSET, box[1] + INSET, box[2] - INSET, box[3] - INSET)
        return self.run(clip(dataset, inner), (1 - SHARE) * eps, seed, bounds=box, n_out=self.n_out)
