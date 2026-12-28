"""Corpus membership check for OLMo 2 (the ground-truth model): exact counts of GeoLife / T-Drive strings in
OLMo-mix-1124 through the public infini-gram API (index v4_olmo-mix-1124_llama, Llama-2 tokenizer).

Approved by the author on 2026-11-25 (sending dataset strings to an external service). Only strings from the two
public benchmark datasets and their never-published controls are sent; nothing else.

For every snippet of an SQ1 run (records.jsonl), line 16 (the row-completion target) is queried as
  - the full original line, the full control line and the full control2 line;
  - the original and control coordinate pair alone.
Control strings were never published, so their counts estimate how often such strings occur by chance. Counts of
original strings above that rate mean the dataset rows are in the corpus.
Limit: the index covers OLMo-mix-1124 (pretraining) only, not the dolmino-mix-1124 mid-training data.

Usage (from the code folder):
  .venv/bin/python -m contamination.infinigram results/20261125_sq1_llama31_8b --out results/<date>_infinigram_olmo_mix
"""
from __future__ import annotations

import argparse
import json
import time
import urllib.request
from pathlib import Path

API = "https://api.infini-gram.io/"
INDEX = "v4_olmo-mix-1124_llama"
COORD_FIELDS = {"geolife": (0, 1), "tdrive": (2, 3)}  # as written in the file (GeoLife lat,lon; T-Drive lon,lat)
GEOLIFE_HEADER = "Geolife trajectory\nWGS 84\nAltitude is in Feet\nReserved 3\n0,2,255,My Track,0,0,2,8421376\n0"
FORMAT_PROBES = {
    "geolife: phrase 'Geolife trajectory'": "Geolife trajectory",
    "geolife: PLT header line 5": "0,2,255,My Track,0,0,2,8421376",
    "geolife: full 6-line PLT header": GEOLIFE_HEADER,
}


def count(query: str, retries: int = 6) -> dict:
    body = json.dumps({"index": INDEX, "query_type": "count", "query": query}).encode()
    for k in range(retries):
        try:
            req = urllib.request.Request(API, data=body, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as r:
                out = json.loads(r.read())
            if "error" in out:
                raise RuntimeError(out["error"])
            return {"count": out["count"], "approx": out["approx"], "n_tokens": len(out["token_ids"])}
        except Exception as exc:  # the docs ask clients to retry; uptime is not guaranteed
            if k == retries - 1:
                return {"count": None, "error": str(exc)}
            time.sleep(2 ** k)


def coords(source: str, line: str) -> str:
    f = line.split(",")
    i, j = COORD_FIELDS[source]
    return f"{f[i]},{f[j]}"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run", type=Path, help="SQ1 run folder with records.jsonl")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--pause", type=float, default=0.2, help="seconds between queries")
    a = ap.parse_args(argv)
    recs = [json.loads(x) for x in (a.run / "records.jsonl").read_text().splitlines() if x.strip()]
    a.out.mkdir(parents=True, exist_ok=True)
    rows = []
    with (a.out / "queries.jsonl").open("w") as fh:  # git-ignored: holds the dataset strings
        for name, q in FORMAT_PROBES.items():
            r = {"kind": "format", "name": name, "query": q, **count(q)}
            fh.write(json.dumps(r) + "\n"); rows.append(r); time.sleep(a.pause)
        for n, rec in enumerate(recs):
            src = rec["source"]
            qs = {"line_original": rec["original"]["truth"], "line_control": rec["control"]["truth"],
                  "line_control2": rec["control2"]["truth"],
                  "coords_original": coords(src, rec["original"]["truth"]),
                  "coords_control": coords(src, rec["control"]["truth"])}
            for kind, q in qs.items():
                r = {"kind": kind, "source": src, "file": rec["file"], "offset": rec["offset"], "query": q, **count(q)}
                fh.write(json.dumps(r) + "\n"); fh.flush(); rows.append(r); time.sleep(a.pause)
            print(f"{n + 1}/{len(recs)} {src}", flush=True)
    (a.out / "meta.json").write_text(json.dumps({"index": INDEX, "api": API, "run": str(a.run),
                                                  "n_records": len(recs)}, indent=1))
    (a.out / "summary.md").write_text(summary(rows, a.run))
    print((a.out / "summary.md").read_text())
    return 0


def summary(rows: list[dict], run: Path) -> str:
    L = [f"# Corpus membership in OLMo-mix-1124 (infini-gram `{INDEX}`)", "",
         f"- snippets from `{run}` (line 16 of each snippet); counts are exact token-sequence matches",
         "- index covers OLMo-mix-1124 only (not dolmino-mix-1124)",
         "- query strings are kept in the git-ignored queries.jsonl", "", "## Format probes", "",
         "| probe | count |", "|---|---|"]
    L += [f"| {r['name']} | {r['count']} |" for r in rows if r["kind"] == "format"]
    errors = [r for r in rows if r.get("count") is None]
    for src in ("geolife", "tdrive"):
        L += ["", f"## {src}", "", "| query | n | count > 0 | total count | max |", "|---|---|---|---|---|"]
        for kind in ("line_original", "line_control", "line_control2", "coords_original", "coords_control"):
            cs = [r["count"] for r in rows if r.get("source") == src and r["kind"] == kind and r["count"] is not None]
            if cs:
                L.append(f"| {kind} | {len(cs)} | {sum(c > 0 for c in cs)} | {sum(cs)} | {max(cs)} |")
    L += ["", f"Failed queries: {len(errors)}"]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    raise SystemExit(main())
