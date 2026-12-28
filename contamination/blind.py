"""SQ1 blind baseline (PLAN.md section 4b): can a classifier that has no language model tell originals from controls?

If it can, a difference in a membership score may come from the format of the control and not from memorisation. Hashed
character 1-4-grams of the whole snippet, L2 logistic regression, 5-fold cross-validation with a snippet and its control
always in the same fold. Compared: the current control, the rotation control, and the first T-Drive control (kept the
original number of decimals, hence trailing zeros), both rejected before the confirmatory run.

Usage (from the code folder): .venv/bin/python -m contamination.blind
"""
from __future__ import annotations

import argparse
import random
import zlib
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from decimal import ROUND_HALF_EVEN, Decimal
from pathlib import Path

import numpy as np
from scipy import sparse, stats

from serialize.snippets import FIELDS, Snippet, rotate

DIM, NGRAM, L2 = 1 << 16, 4, 1.0


def features(texts: list[str]) -> sparse.csr_matrix:
    """log(1 + count) of hashed character 1..4-grams."""
    idx, ptr, val = [], [0], []
    for t in texts:
        b = t.encode()
        h = np.fromiter((zlib.crc32(b[i:i + n]) % DIM for n in range(1, NGRAM + 1) for i in range(len(b) - n + 1)), np.int64)
        u, c = np.unique(h, return_counts=True)
        idx.append(u), val.append(np.log1p(c)), ptr.append(ptr[-1] + len(u))
    return sparse.csr_matrix((np.concatenate(val), np.concatenate(idx), ptr), shape=(len(texts), DIM))


def fit(K: np.ndarray, l2: float = L2) -> np.ndarray:
    """L2 logistic regression without intercept on pair differences (every label +1), solved in the dual by Newton
    steps: w = D' a, with a = p / l2 and p = 1 - sigmoid(score). K = D D'. Returns a."""
    a = np.zeros(len(K))
    for _ in range(50):
        m = K @ a
        p = 1 / (1 + np.exp(np.clip(m, -500, 500)))
        W = p * (1 - p)
        step = np.linalg.solve(l2 * np.eye(len(K)) + W[:, None] * K, p - l2 * a)
        a += step
        if np.abs(step).max() < 1e-8:
            break
    return a


def cv_scores(K: np.ndarray, repeats: int, folds: int = 5) -> np.ndarray:
    """Held-out score of every pair difference, averaged over `repeats` random fold splits. Score > 0: the classifier
    puts the first text of the pair (the original) on the original side."""
    n, s = len(K), np.zeros(len(K))
    for r in range(repeats):
        fold = np.random.default_rng(r).permutation(n) % folds
        for k in range(folds):
            tr, te = np.flatnonzero(fold != k), np.flatnonzero(fold == k)
            s[te] += K[np.ix_(te, tr)] @ fit(K[np.ix_(tr, tr)])
    return s / repeats


def auc(s: np.ndarray) -> float:
    """AUC of the scores of originals (s) against those of their controls (-s): pair centring makes them mirror images."""
    return float(stats.mannwhitneyu(s, -s).statistic / len(s) ** 2)


def evaluate(origs: list[str], ctrls: list[str], repeats: int = 5, n_perm: int = 999, seed: int = 0) -> dict:
    """Cross-validated AUC with a bootstrap interval over pairs, and a permutation p that swaps the two labels inside
    random pairs and repeats the whole cross-validation (valid although the folds share training pairs)."""
    n = len(origs)
    X = features(origs + ctrls)
    D = (X[:n] - X[n:]) / 2
    K = np.asarray((D @ D.T).todense())
    s = cv_scores(K, repeats)
    rng = np.random.default_rng(seed)
    boot = [auc(s[rng.integers(0, n, n)]) for _ in range(2000)]
    null = []
    for _ in range(n_perm):
        f = rng.choice([-1.0, 1.0], n)
        null.append(auc(cv_scores(K * np.outer(f, f), repeats)))  # a swapped pair has the opposite difference
    obs = auc(s)
    return {"n": n, "auc": obs, "ci95": [float(np.percentile(boot, q)) for q in (2.5, 97.5)], "wins": int((s > 0).sum()),
            "p": (1 + sum(x >= obs for x in null)) / (n_perm + 1), "null_mean": float(np.mean(null)) if null else None}


def leading(s: Snippet) -> str:
    """Only the place: both coordinates of every line cut at the 4th decimal."""
    cut = lambda x: (x + "0000")[:x.index(".") + 5]
    return "\n".join(",".join(cut(ln.split(",")[k]) for k in FIELDS[s.source]) for ln in s.lines) + "\n"


def first_tdrive_control(s: Snippet, dlat: str, dlon: str) -> Snippet:
    """The rejected control of 2026-11-24 for T-Drive: offset added, original number of decimals kept."""
    ilat, ilon = FIELDS[s.source]
    out = []
    for ln in s.lines:
        r = ln.split(",")
        for i, d in ((ilat, dlat), (ilon, dlon)):
            v = Decimal(r[i])
            r[i] = str((v + Decimal(d)).quantize(v, rounding=ROUND_HALF_EVEN))
        out.append(",".join(r))
    return replace(s, lines=tuple(out), variant="control_translate_v1")


def _job(job):
    src, name, A, B = job
    r = evaluate(A, B)
    return (f"| {src} | {name} | {r['n']} | {r['auc']:.3f} | [{r['ci95'][0]:.3f}, {r['ci95'][1]:.3f}] | "
            f"{r['wins']} / {r['n']} | {r['p']:.3f} |")


def main(argv=None) -> int:
    from contamination.rebuild import _offset, confirmatory
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=Path("results/20261220_sq1_blind"))
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args(argv)
    jobs, cells = [], []
    for src, S in confirmatory(control3=True).items():
        rng, text = random.Random(f"blind-{src}"), lambda v: [s.text for s in v]
        O = S["original"]
        jobs += [(src, "current control (k x 0.0001 deg)", text(O), text(S["control"])),
                 (src, "same, coordinates cut at the 4th decimal", [leading(s) for s in O], [leading(s) for s in S["control"]]),
                 (src, "placebo: control vs control2", text(S["control"]), text(S["control2"])),
                 (src, "third-decimal control (k x 0.001 deg)", text(O), text(S["control3"])),
                 (src, "rotation (rejected)", text(O), text([rotate(s, rng.uniform(90, 270)) for s in O]))]
        if src == "tdrive":
            jobs.append((src, "first translation, trailing zeros (rejected)", text(O), text(
                [first_tdrive_control(s, _offset(rng, "0.0001"), _offset(rng, "0.0001")) for s in O])))
        for v in ("original", "control", "control2", "control3"):
            xy = [[ln.split(",")[k] for k in FIELDS[src]] for s in S[v] for ln in s.lines]
            first = {tuple(x[:x.index(".") + 4] for x in xy[i]) for i in range(0, len(xy), 20)}
            zero = sum(any(x.endswith("0") for p in xy[i:i + 20] for x in p) for i in range(0, len(xy), 20))
            cells.append(f"| {src} | {v} | {len(first)} | {zero} |")
    with ProcessPoolExecutor(a.workers) as ex:
        rows = list(ex.map(_job, jobs))
    L = ["# SQ1: blind baseline (no language model; post hoc)", "",
         "Hashed character 1-4-grams, L2 logistic regression on pair differences, 5-fold CV averaged over 5 fold splits, "
         "p from 999 label swaps inside pairs. The confirmatory snippets were rebuilt and equal the stored line 16 of "
         "every variant.", "", "| dataset | texts | pairs | AUC | 95% CI (bootstrap) | original scored higher | p (permutation) |",
         "|---|---|---|---|---|---|---|", *rows, "",
         "Where the signal can come from: distinct 0.001-degree cells of the first line (originals share popular places, a "
         "translation blurs them) and snippets with a coordinate ending in 0.", "",
         "| dataset | texts | distinct cells (of 500) | snippets with a trailing zero |", "|---|---|---|---|", *cells]
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "summary.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
