"""SQ3 validation references (paper Section 3.7, "Validation").

A Laplace counting query: the input is a list of records, the output is len(records) + Lap(1 / eps_used),
sensitivity 1 under add/remove-one neighbours. The correct mechanism uses eps_used = eps. The planted bug
calibrates the noise to 2 * eps while eps is claimed, so its true guarantee is 2 * eps.
The neighbouring pair is D (n records) and D' = D + one record; the score is the output itself.
"""
from __future__ import annotations

import numpy as np


def laplace_count(data, eps: float, seed: int) -> float:
    return len(data) + np.random.default_rng(seed).laplace(0.0, 1.0 / eps)


def laplace_count_buggy(data, eps: float, seed: int) -> float:
    return len(data) + np.random.default_rng(seed).laplace(0.0, 1.0 / (2 * eps))


def identity(x: float) -> float:
    return float(x)


def pair(n: int = 100) -> tuple[list[int], list[int]]:
    """(negative, positive): D and D' = D + one record (the positive input gives higher counts)."""
    d = list(range(n))
    return d, d + [n]
