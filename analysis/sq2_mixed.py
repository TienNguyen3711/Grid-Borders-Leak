"""SQ2 pooled mixed-effects logistic model (PLAN.md section 3, SQ2 run 1 plan of 2026-12-07, secondary analysis):
hit ~ variant + model + cell + (1 | person) over the 936 queries of run 1, fitted with lme4 (R) by
analysis/sq2_mixed.R. The variant x model interaction is exploratory (not in the plan).
The per-query table (person, model, cell, variant, hit) goes to a temporary file that is deleted afterwards.
Usage (from the code folder): .venv/bin/python -m analysis.sq2_mixed [--out results/<date>_sq2_mixed]
"""
import argparse, csv, json, subprocess, tempfile
from pathlib import Path

MODELS = ["llama31_8b", "olmo2_13b", "gemma3_12b", "qwen3_14b"]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="results/20261207_sq2_{m}")
    ap.add_argument("--out", type=Path, default=Path("results/20261213_sq2_mixed"))
    ap.add_argument("--title", default="run 1, secondary analysis", help="which run, for the heading of summary.md")
    a = ap.parse_args(argv)
    rows = []
    for m in MODELS:
        recs = [json.loads(x) for x in Path(a.runs.format(m=m), "records.jsonl").read_text().splitlines() if x.strip()]
        assert len(recs) == 234, (m, len(recs))
        rows += [(r["person"], m, int(r["cell_m"]), r["variant"], int(bool(r["hit"]))) for r in recs]
    with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, newline="") as f:
        w = csv.writer(f); w.writerow(["person", "model", "cell", "variant", "hit"]); w.writerows(rows)
        tmp = Path(f.name)
    try:
        res = subprocess.run(["Rscript", str(Path(__file__).with_name("sq2_mixed.R")), str(tmp)],
                             capture_output=True, text=True, check=True)
    finally:
        tmp.unlink()
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "summary.md").write_text(
        f"# SQ2 pooled mixed-effects logistic model ({a.title})\n\n"
        f"- runs `{a.runs}`, {len(rows)} queries; reference levels: control, llama31_8b, 250 m\n"
        "- planned model: hit ~ variant + model + cell + (1 | person); variant x model is exploratory\n\n"
        "```\n" + res.stdout + ("\n" + res.stderr if res.stderr.strip() else "") + "```\n")
    print(res.stdout, res.stderr)


if __name__ == "__main__":
    main()
