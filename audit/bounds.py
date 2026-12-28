"""SQ3: epsilon lower bound from a distinguishing test (paper Section 3.7, Eq. eps-lb).

For an epsilon-DP mechanism every test satisfies FPR + e^eps FNR >= 1 and FNR + e^eps FPR >= 1
(Jagielski et al. 2020; Nasr et al. 2021). With one-sided Clopper-Pearson upper limits on both rates,

    eps_LB = max{ ln((1 - FPR_up) / FNR_up), ln((1 - FNR_up) / FPR_up) },

which holds with confidence >= 1 - 2 * (1 - level) (union bound): level 0.975 per rate gives 95% overall.
"""
from __future__ import annotations

import math

from scipy.stats import beta

LEVEL = 0.975  # one-sided level per rate; overall confidence 1 - 2 * (1 - LEVEL) = 0.95


def cp_upper(k: int, n: int, level: float = LEVEL) -> float:
    """One-sided Clopper-Pearson upper limit for a binomial proportion with k successes in n trials."""
    if n <= 0:
        raise ValueError("n must be positive")
    if not 0 <= k <= n:
        raise ValueError("k must lie in [0, n]")
    if k == n:
        return 1.0
    return float(beta.ppf(level, k + 1, n - k))


def eps_from_rates(fpr: float, fnr: float) -> float:
    """Largest eps excluded by rates (fpr, fnr); 0 when the rates exclude nothing."""
    cands = [0.0]
    if fnr > 0 and 1 - fpr > fnr:
        cands.append(math.log((1 - fpr) / fnr))
    if fpr > 0 and 1 - fnr > fpr:
        cands.append(math.log((1 - fnr) / fpr))
    if fnr == 0 and fpr < 1 or fpr == 0 and fnr < 1:
        return math.inf  # only reachable with point estimates, never with Clopper-Pearson limits
    return max(cands)


def eps_lower_bound(fp: int, n_neg: int, fn: int, n_pos: int, level: float = LEVEL) -> dict:
    """eps_LB from fp false positives in n_neg runs on the negative input and fn false negatives
    in n_pos runs on the positive input."""
    fpr_up = cp_upper(fp, n_neg, level)
    fnr_up = cp_upper(fn, n_pos, level)
    return {"fp": fp, "n_neg": n_neg, "fn": fn, "n_pos": n_pos, "level": level,
            "fpr_up": fpr_up, "fnr_up": fnr_up, "eps_lb": eps_from_rates(fpr_up, fnr_up)}


def ceiling(n: int, level: float = LEVEL) -> float:
    """Largest eps_LB this design can show: no error in n runs on each input."""
    return eps_lower_bound(0, n, 0, n, level)["eps_lb"]


def bonferroni_level(n_settings: int, overall: float = 0.95) -> float:
    """Per-rate one-sided level so that all n_settings bounds hold jointly with confidence `overall`."""
    return 1 - (1 - overall) / (2 * n_settings)
