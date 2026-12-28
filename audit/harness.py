"""SQ3 audit harness: run a mechanism many times on two neighbouring inputs, score each output,
fix the threshold on separate runs, and bound epsilon from the main runs (paper Section 3.7).

A mechanism is any callable `mech(dataset, epsilon, seed) -> output`; a score is any callable
`score(output) -> float`. The test decides for the POSITIVE input when score > tau, so the positive
input is the one expected to give higher scores (D' with the canary; D with the person kept).
"""
from __future__ import annotations

import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from typing import Any, Callable, Sequence

import numpy as np
from scipy.stats import beta

from audit.bounds import LEVEL, eps_lower_bound

Mechanism = Callable[[Any, float, int], Any]
Score = Callable[[Any], float]


def seeds_for(base: int, label: str, n: int) -> list[int]:
    """Distinct, reproducible 32-bit seeds per (base, label): threshold and main runs never share seeds."""
    tag = int.from_bytes(label.encode(), "little") % (2**31)
    ss = np.random.SeedSequence([base, tag])
    return [int(s.generate_state(1)[0]) for s in ss.spawn(n)]


def _chunk(args):
    """Score a block of runs in one worker. A mechanism with `many(data, eps, seeds)` runs the block at once
    (AdaTrace: one JVM per block); otherwise one call per seed."""
    mech, score, data, eps, seeds = args
    if hasattr(mech, "many"):
        return [float(score(o)) for o in mech.many(data, eps, seeds)]
    return [float(score(mech(data, eps, s))) for s in seeds]


def run_scores(mech: Mechanism, score: Score, data, eps: float, seeds: Sequence[int], n_jobs: int = 1) -> np.ndarray:
    seeds = list(seeds)
    if n_jobs == 1:
        return np.array(_chunk((mech, score, data, eps, seeds)))
    n_chunks = min(len(seeds), 4 * n_jobs)
    blocks = [seeds[i::n_chunks] for i in range(n_chunks)]
    with ProcessPoolExecutor(max_workers=n_jobs) as ex:
        res = list(ex.map(_chunk, [(mech, score, data, eps, b) for b in blocks]))
    out = np.empty(len(seeds))
    for i, r in enumerate(res):
        out[i::n_chunks] = r
    return out


def choose_threshold(s_neg: np.ndarray, s_pos: np.ndarray, level: float = LEVEL) -> float:
    """tau maximising eps_LB on the threshold runs (candidates: midpoints between distinct scores)."""
    u = np.unique(np.concatenate([s_neg, s_pos]))
    cands = np.concatenate([[u[0] - 1.0], (u[:-1] + u[1:]) / 2]) if len(u) > 1 else np.array([u[0] - 1.0])
    s_neg_sorted, s_pos_sorted = np.sort(s_neg), np.sort(s_pos)
    fp = len(s_neg) - np.searchsorted(s_neg_sorted, cands, side="right")  # neg scores > tau
    fn = np.searchsorted(s_pos_sorted, cands, side="right")  # pos scores <= tau
    n0, n1 = len(s_neg), len(s_pos)
    fpr = np.where(fp == n0, 1.0, beta.ppf(level, fp + 1, np.maximum(n0 - fp, 1)))
    fnr = np.where(fn == n1, 1.0, beta.ppf(level, fn + 1, np.maximum(n1 - fn, 1)))
    with np.errstate(divide="ignore", invalid="ignore"):
        a = np.where(1 - fpr > fnr, np.log((1 - fpr) / fnr), 0.0)
        b = np.where(1 - fnr > fpr, np.log((1 - fnr) / fpr), 0.0)
    e = np.maximum(np.maximum(a, b), 0.0)
    i = int(np.argmax(e))  # first maximum; ties keep the lowest tau
    assert abs(e[i] - eps_lower_bound(int(fp[i]), n0, int(fn[i]), n1, level)["eps_lb"]) < 1e-9
    return float(cands[i])


@dataclass
class AuditResult:
    eps_claimed: float
    tau: float
    n_threshold: int
    n_main: int
    bound: dict
    seconds: float
    extra: dict = field(default_factory=dict)
    scores: dict = field(default_factory=dict, repr=False)

    @property
    def eps_lb(self) -> float:
        return self.bound["eps_lb"]

    @property
    def violation(self) -> bool:
        return self.eps_lb > self.eps_claimed

    def as_dict(self) -> dict:
        return {"eps_claimed": self.eps_claimed, "tau": self.tau, "n_threshold": self.n_threshold,
                "n_main": self.n_main, **self.bound, "violation": self.violation,
                "seconds": round(self.seconds, 1), **self.extra}


def audit(mech: Mechanism, score: Score, d_neg, d_pos, eps: float, n_threshold: int, n_main: int,
          seed: int = 0, level: float = LEVEL, n_jobs: int = 1, return_scores: bool = False) -> AuditResult:
    t0 = time.time()
    thr_neg = run_scores(mech, score, d_neg, eps, seeds_for(seed, "thr-neg", n_threshold), n_jobs)
    thr_pos = run_scores(mech, score, d_pos, eps, seeds_for(seed, "thr-pos", n_threshold), n_jobs)
    tau = choose_threshold(thr_neg, thr_pos, level)
    s_neg = run_scores(mech, score, d_neg, eps, seeds_for(seed, "main-neg", n_main), n_jobs)
    s_pos = run_scores(mech, score, d_pos, eps, seeds_for(seed, "main-pos", n_main), n_jobs)
    fp, fn = int((s_neg > tau).sum()), int((s_pos <= tau).sum())
    scores = ({"thr_neg": thr_neg, "thr_pos": thr_pos, "main_neg": s_neg, "main_pos": s_pos}
              if return_scores else {})
    return AuditResult(eps, tau, n_threshold, n_main, eps_lower_bound(fp, n_main, fn, n_main, level),
                       time.time() - t0, scores=scores)
