"""Rebuild the confirmatory SQ1 snippets and controls (seed 1, 500 per dataset) without a model, and check them against
the stored records. Same calls in the same order as contamination.sq1.main, so the shared random stream matches."""
from __future__ import annotations

import json
import random
from decimal import Decimal
from pathlib import Path

from serialize.snippets import sample, translate

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "results" / "20261207_sq1conf_llama31_8b"


def _offset(rng: random.Random, unit: str) -> str:
    return str(Decimal(unit) * rng.choice([-1, 1]) * rng.randint(1, 9))


def used_files(runs) -> dict[str, set[str]]:
    out: dict[str, set[str]] = {}
    for run in runs:
        for x in (ROOT / run / "records.jsonl").read_text().splitlines():
            if x.strip():
                r = json.loads(x)
                out.setdefault(r["source"], set()).add(r["file"])
    return out


def confirmatory(control3: bool = False) -> dict[str, dict[str, list]]:
    """{source: {original, control, control2[, control3]}}, checked against the stored line 16 of every variant.
    control3 = translation at the third decimal, drawn from its own generator."""
    meta = json.loads((REFERENCE / "meta.json").read_text())
    stored: dict[str, list] = {}
    for x in (REFERENCE / "records.jsonl").read_text().splitlines():
        r = json.loads(x)
        stored.setdefault(r["source"], []).append(r)
    excluded, rng, out = used_files(meta["exclude_runs"]), random.Random(meta["seed"]), {}
    for src in ("geolife", "tdrive"):
        origs = sample(src, meta["n_per_source"], n_lines=meta["n_lines"], seed=meta["seed"], exclude=frozenset(excluded[src]))
        S = {"original": origs, "control": [translate(s, _offset(rng, "0.0001"), _offset(rng, "0.0001")) for s in origs],
             "control2": [translate(s, _offset(rng, "0.0001"), _offset(rng, "0.0001")) for s in origs]}
        for i, r in enumerate(stored[src]):
            assert (origs[i].file, origs[i].offset) == (r["file"], r["offset"]), (src, i)
            for v in S:
                assert S[v][i].lines[15] == r[v]["truth"], (src, i, v)
        if control3:
            r3 = random.Random(f"control3-{src}")
            S["control3"] = [translate(s, _offset(r3, "0.001"), _offset(r3, "0.001")) for s in origs]
        out[src] = S
    return out
