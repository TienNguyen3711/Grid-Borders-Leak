"""SQ1 post hoc analyses on the stored confirmatory records (PLAN.md section 4b): equivalence tests, an omnibus
sign-flip test, and the paired risk difference for exact coordinates. No model is queried.

Usage (from the code folder): .venv/bin/python -m analysis.sq1_posthoc
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
from scipy import stats

MODELS = ("llama31_8b", "olmo2_13b", "gemma3_12b", "qwen3_14b")
SOURCES = ("geolife", "tdrive")
MARGIN = 0.175  # dz; target of the power analysis of 2026-12-05, before the confirmatory data
# Direction that memorisation predicts for original - control: higher Min-K%, lower CoDeC delta.
MEASURES = {"min_k20": ("Min-K%", +1), "codec_delta": ("CoDeC delta", -1)}


def tost(d, margin: float = MARGIN) -> dict:
    """Two one-sided paired t tests of |dz| < margin; equivalent at 5% iff the 90% CI of dz lies inside +-margin."""
    d = np.asarray(d, float)
    n, dz = len(d), d.mean() / d.std(ddof=1)
    half = stats.t.ppf(0.95, n - 1) / math.sqrt(n)
    p = max(stats.t.sf(math.sqrt(n) * (dz + margin), n - 1), stats.t.cdf(math.sqrt(n) * (dz - margin), n - 1))
    return {"n": n, "dz": float(dz), "ci90": [float(dz - half), float(dz + half)], "p": float(p)}


def omnibus(D, sign=None, n_perm: int = 10000, seed: int = 0) -> dict:
    """D: snippets x tests matrix of paired differences. One random sign per snippet flips all its columns together, so
    the dependence between models and measures is kept. `any`: sum of squared z (some shift, any direction);
    `directional`: sum of sign_j * z_j (a common shift in the direction memorisation predicts; one-sided)."""
    D = np.asarray(D, float)
    n, sign = len(D), np.ones(D.shape[1]) if sign is None else np.asarray(sign, float)
    ss = (D ** 2).sum(0)

    def z(m):  # m: mean differences, (..., tests); sum of squares does not change under sign flips
        return m * n / np.sqrt(ss - n * m ** 2) * math.sqrt((n - 1) / n)

    rng = np.random.default_rng(seed)
    null = z(rng.choice([-1.0, 1.0], size=(n_perm, n)) @ D / n)
    obs = z(D.mean(0))
    p = lambda a, b: float((1 + np.sum(a >= b - 1e-12)) / (n_perm + 1))
    return {"n": n, "tests": D.shape[1], "any": float((obs ** 2).sum()), "p_any": p((null ** 2).sum(1), (obs ** 2).sum()),
            "directional": float(obs @ sign), "p_directional": p(null @ sign, obs @ sign)}


def risk_difference(a, b, level: float = 0.90) -> dict:
    """Paired difference in proportions, Agresti-Min interval (0.5 added to every cell of the 2 x 2 table)."""
    a, b = np.asarray(a, bool), np.asarray(b, bool)
    n, n10, n01 = len(a), int((a & ~b).sum()), int((~a & b).sum())
    N, p10, p01 = n + 2, (n10 + 0.5) / (n + 2), (n01 + 0.5) / (n + 2)
    half = stats.norm.ppf((1 + level) / 2) * math.sqrt((p10 + p01 - (p10 - p01) ** 2) / N)
    return {"hits": (int(a.sum()), int(b.sum())), "rd": (n10 - n01) / n, "ci": [p10 - p01 - half, p10 - p01 + half]}


def holm(ps) -> list[float]:
    adj, run = [0.0] * len(ps), 0.0
    for k, i in enumerate(sorted(range(len(ps)), key=lambda i: ps[i])):
        run = max(run, min(1.0, (len(ps) - k) * ps[i]))
        adj[i] = run
    return adj


def load(model: str) -> dict:
    out = {}
    for r in map(json.loads, Path(f"results/20261207_sq1conf_{model}/records.jsonl").open()):
        out.setdefault(r["source"], []).append(r)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=Path("results/20261220_sq1_posthoc"))
    a = ap.parse_args(argv)
    R = {m: load(m) for m in MODELS}
    for s in SOURCES:  # the omnibus test needs the same snippets in the same order in every run
        keys = [[(r["file"], r["offset"]) for r in R[m][s]] for m in MODELS]
        assert all(k == keys[0] for k in keys) and len(keys[0]) == 500, s
    diff = lambda m, s, k: np.array([r["original"][k] - r["control"][k] for r in R[m][s]])
    rows = [(m, s, k, tost(diff(m, s, k))) for m in MODELS for s in SOURCES for k in MEASURES]
    adj = holm([t["p"] for *_, t in rows])
    L = ["# SQ1: equivalence, omnibus test and risk differences (post hoc, stored confirmatory records)", "",
         f"## Equivalence of original and control (TOST, margin dz = {MARGIN})", "",
         "| model | dataset | measure | dz | 90% CI | p (TOST) | Holm over 16 | equivalent at 5% |", "|---|---|---|---|---|---|---|---|"]
    for (m, s, k, t), h in zip(rows, adj):
        L.append(f"| {m} | {s} | {MEASURES[k][0]} | {t['dz']:+.3f} | [{t['ci90'][0]:+.3f}, {t['ci90'][1]:+.3f}] | "
                 f"{t['p']:.4f} | {h:.4f} | {'yes' if h < 0.05 else 'no'} |")
    L += ["", "## Omnibus sign-flip test (all models and both measures of a snippet flipped together)", "",
          "| dataset | snippets | tests | sum of z^2 | p | directional sum | p (one-sided) |", "|---|---|---|---|---|---|---|"]
    sign = [MEASURES[k][1] for _ in MODELS for k in MEASURES]
    for s in SOURCES:
        o = omnibus(np.column_stack([diff(m, s, k) for m in MODELS for k in MEASURES]), sign)
        L.append(f"| {s} | {o['n']} | {o['tests']} | {o['any']:.2f} | {o['p_any']:.4f} | {o['directional']:+.2f} | {o['p_directional']:.4f} |")
    L += ["", "## Exact coordinates of line 16: paired risk difference (Agresti-Min 90% CI; no margin was fixed)", "",
          "| model | dataset | original | control | difference | 90% CI |", "|---|---|---|---|---|---|"]
    for m in MODELS:
        for s in SOURCES:
            r = risk_difference([x["original"]["exact_coords"] for x in R[m][s]], [x["control"]["exact_coords"] for x in R[m][s]])
            L.append(f"| {m} | {s} | {r['hits'][0]} | {r['hits'][1]} | {r['rd']:+.3f} | [{r['ci'][0]:+.3f}, {r['ci'][1]:+.3f}] |")
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "summary.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
