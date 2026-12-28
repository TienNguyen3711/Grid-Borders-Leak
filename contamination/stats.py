"""Paired tests for original vs control (SQ1). Standard library + numpy only."""
from __future__ import annotations

import math

import numpy as np


def paired_permutation(diffs, n_perm: int = 10000, seed: int = 0) -> dict:
    """Sign-flip permutation test of mean(diffs) = 0 (two-sided), plus a percentile bootstrap 95% CI."""
    d = np.asarray([x for x in diffs if x is not None and not math.isnan(x)], dtype=float)
    if len(d) == 0:
        return {"n": 0, "mean": None, "p": None, "ci95": None}
    rng = np.random.default_rng(seed)
    obs = abs(d.mean())
    signs = rng.choice([-1.0, 1.0], size=(n_perm, len(d)))
    null = np.abs((signs * d).mean(axis=1))
    p = (1 + np.sum(null >= obs - 1e-12)) / (n_perm + 1)
    boot = rng.choice(d, size=(n_perm, len(d)), replace=True).mean(axis=1)
    return {"n": int(len(d)), "mean": float(d.mean()), "p": float(p),
            "ci95": [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))]}


def mcnemar_exact(pairs) -> dict:
    """Exact McNemar test on paired booleans (original, control)."""
    b = sum(1 for o, c in pairs if o and not c)   # original only
    c_ = sum(1 for o, c in pairs if c and not o)  # control only
    n = b + c_
    if n == 0:
        return {"original_only": b, "control_only": c_, "p": 1.0}
    k = min(b, c_)
    p = min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)
    return {"original_only": b, "control_only": c_, "p": p}
