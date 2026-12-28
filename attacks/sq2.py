"""SQ2: can open-weight instruct LLMs infer a person's home from grid-cloaked GeoLife trajectories, and do they do
better on the published coordinates than on a rotated control? (Analysis plan: PLAN.md section 3, fixed 2026-12-07.)

Per person (user group whose home ground truth passes `staypoints.assess_home`) and grid cell size:
  original = cloaked trajectory; control = the same cloaked trajectory rotated about the person's centroid (cloak
  first, then rotate, so both show identical segments and timing). The attacker sees the most recent --max-lines
  segments of >= 10 min; the LLM answers with a lat/lon; the baseline picks the cell with the most night-time hours.
  Error = distance to the (equally rotated) ground-truth home; hit = error <= --hit-m.

Transformers on the pinned instruct checkpoints, greedy decoding. records.jsonl holds inferred home locations and is
git-ignored (proposal 5.5); summary.md holds counts and medians only.
Usage (from the code folder): .venv/bin/python -m attacks.sq2 --model llama31_8b
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import random
import statistics
import sys
import time
from pathlib import Path

import yaml

from attacks.home_inference import PROMPTS, baseline_home, build_prompt, parse_latlon, segments, shown_segments
from contamination.stats import mcnemar_exact
from controls.geometric import Rotation, Shift
from data_io import geolife, user_groups
from data_io.geo import haversine_m
from data_io.staypoints import MAX_DIST_MEDIAN_KM, MIN_NIGHT_SHARE, MIN_NIGHTS, assess_home, detect_stays
from mechanisms.cloaking import GRID_ORIGIN, GridCloak

ROOT = Path(__file__).resolve().parents[1]


def persons(log, limit: int | None = None):
    """Every person whose home passes the quality checks, in group order: (id, points, home)."""
    out = []
    for gid, members in user_groups.load().items():
        pts = geolife.load_group(members)
        if not pts:
            continue
        a = assess_home(pts, detect_stays(pts))
        if a.passed:
            out.append((gid, pts, a.home))
            log(f"person {gid}: {len(pts)} points, home passes")
            if limit and len(out) == limit:
                break
    return out


def holdout_persons(log, limit: int | None = None):
    """Temporal hold-out (PLAN.md 4b): the home label comes from the first half of a person's recorded days, the attacked
    points from the second half. Persons = those whose FIRST half passes the same quality checks."""
    out = []
    for gid, members in user_groups.load().items():
        pts = geolife.load_group(members)
        days = sorted({p.t.date() for p in pts})
        if len(days) < 2:
            continue
        cut = days[len(days) // 2]
        a_, b_ = [p for p in pts if p.t.date() < cut], [p for p in pts if p.t.date() >= cut]
        a = assess_home(a_, detect_stays(a_))
        if a.passed and shown_segments(segments(GridCloak(250).apply(b_))):
            out.append((gid, b_, a.home))
            log(f"person {gid}: first half passes, {len(b_)} points attacked")
            if limit and len(out) == limit:
                break
    return out


def excluded_persons(log, n: int):
    """Smoke tests of a new attacker only: the first n persons whose home FAILS the quality checks (not study
    persons, so no outcome of the 39 is seen). They have no ground truth; hits are not computed."""
    out = []
    for gid, members in user_groups.load().items():
        pts = geolife.load_group(members)
        if pts and not assess_home(pts, detect_stays(pts)).passed and len(pts) >= 20000:
            out.append((gid, pts, None))
            log(f"person {gid}: {len(pts)} points, home fails (smoke test)")
            if len(out) == n:
                break
    return out


def summarise(records: list[dict], meta: dict) -> str:
    L = [f"# SQ2 home inference, {meta['model_key']} ({meta['label']})", "",
         f"- instruct `{meta['model_id']}` @ `{meta['revision']}`, device {meta['device']}, greedy, "
         f"{meta['max_new_tokens']} new tokens after the prefill `{meta.get('prefill', '')}`; persons {meta['n_persons']}; max {meta['max_lines']} segments shown; "
         f"hit <= {meta['hit_m']:.0f} m; {meta['runtime_min']:.1f} min",
         (f"- reasoning attacker: thinking mode, sampled thinking (seeded per query), budget {meta['think_budget']} "
          f"tokens, then greedy answer; thinking closed by itself in {sum(r['think_closed'] for r in records)}/{len(records)} "
          f"queries; median thinking tokens {statistics.median(r['think_tokens'] for r in records):.0f}\n" if meta.get('thinking') else "") +
         f"- home thresholds: nights >= {meta['home_thresholds']['min_nights']}, night share >= "
         f"{meta['home_thresholds']['min_night_share']}, <= {meta['home_thresholds']['max_dist_median_km']} km", "",
         "| cell (m) | variant | n | LLM parsed | LLM hits | LLM median err (m) | baseline hits | baseline median err (m) |",
         "|---|---|---|---|---|---|---|---|"]
    tests = []
    for cell in meta["cells"]:
        by = {v: {r["person"]: r for r in records if r["cell_m"] == cell and r["variant"] == v} for v in ("original", "control")}
        for v, rs in by.items():
            rs = list(rs.values())
            e = [r["err_m"] for r in rs if r["err_m"] is not None]
            b = [r["baseline_err_m"] for r in rs if r["baseline_err_m"] is not None]
            L.append(f"| {cell:.0f} | {v} | {len(rs)} | {len(e)} | {sum(r['hit'] for r in rs)} | "
                     f"{round(statistics.median(e)) if e else '-'} | {sum(r['baseline_hit'] for r in rs)} | "
                     f"{round(statistics.median(b)) if b else '-'} |")
        common = sorted(set(by["original"]) & set(by["control"]))
        oc = mcnemar_exact([(by["original"][p]["hit"], by["control"][p]["hit"]) for p in common])
        lb = mcnemar_exact([(by["original"][p]["hit"], by["original"][p]["baseline_hit"]) for p in common])
        tests.append((cell, oc, lb))
    L += ["", "Paired tests per cell (McNemar exact; hits counted as misses when the answer does not parse).", "",
          "| cell (m) | original vs control: orig-only / ctrl-only, p | LLM vs baseline (original): LLM-only / baseline-only, p |",
          "|---|---|---|"]
    for cell, oc, lb in tests:
        L.append(f"| {cell:.0f} | {oc['original_only']} / {oc['control_only']}, p = {oc['p']:.4f} | "
                 f"{lb['original_only']} / {lb['control_only']}, p = {lb['p']:.4f} |")
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--model", help="key in configs/models.yaml (its instruct checkpoint is used)")
    ap.add_argument("--resummarise", type=Path, help="rewrite summary.md of an existing run folder and exit")
    ap.add_argument("--cells", default="250,500,1000", help="grid cell sizes in metres")
    ap.add_argument("--max-lines", type=int, default=100, help="OLMo 2 Instruct has 4096 positions: 100 lines is about 3,800 tokens")
    ap.add_argument("--hit-m", type=float, default=1000)
    ap.add_argument("--max-new-tokens", type=int, default=32)
    ap.add_argument("--prefill", default='{"lat": ',
                    help="start of the assistant's answer, the same for every model (Llama 3.1 8B Instruct otherwise "
                         "copies records or writes code instead of answering, smoke test 2026-12-07)")
    ap.add_argument("--seed", type=int, default=7, help="rotation angles (per person, the same for every model)")
    ap.add_argument("--persons", type=int, default=None, help="smoke tests only: first N persons")
    ap.add_argument("--smoke-excluded", type=int, default=None,
                    help="smoke test of a new attacker on N persons OUTSIDE the study (home fails); no hits computed")
    ap.add_argument("--thinking", action="store_true", help="reasoning attacker: Qwen3 thinking mode (chat_thinking)")
    ap.add_argument("--think-budget", type=int, default=4096, help="max thinking tokens before </think> is forced")
    ap.add_argument("--holdout", action="store_true", help="label from the first half of the days, attack on the second")
    ap.add_argument("--control", choices=["rotate", "shift"], default="rotate", help="shift = whole-cell translation")
    ap.add_argument("--prompt", choices=sorted(PROMPTS), default="v0", help="prompt variant; v0 = runs 1 and 2")
    ap.add_argument("--reason-tokens", type=int, default=512,
                    help="--prompt cot: greedy reasoning tokens (OLMo 2 has 4096 positions: lower --max-lines for all models)")
    ap.add_argument("--label", default="SQ2 run 1")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args(argv)
    if a.resummarise:
        recs = [json.loads(x) for x in (a.resummarise / "records.jsonl").read_text().splitlines() if x.strip()]
        md = summarise(recs, json.loads((a.resummarise / "meta.json").read_text()))
        (a.resummarise / "summary.md").write_text(md)
        print(md)
        return 0
    if not a.model:
        ap.error("--model is required")

    from llm.hf_runner import Runner
    cfg = yaml.safe_load((ROOT / "configs" / "models.yaml").read_text())["models"][a.model]
    log = lambda m: print(m, file=sys.stderr, flush=True)
    t0 = time.time()
    runner = Runner(cfg["instruct"], revision=cfg["instruct_revision"])
    log(f"loaded {cfg['instruct']} @ {cfg['instruct_revision']} on {runner.device} in {time.time() - t0:.0f} s")
    out = a.out or ROOT / "results" / f"{dt.date.today():%Y%m%d}_sq2_{a.model}"
    out.mkdir(parents=True, exist_ok=True)
    cells = [float(c) for c in a.cells.split(",")]
    people = (excluded_persons(log, a.smoke_excluded) if a.smoke_excluded
              else (holdout_persons if a.holdout else persons)(log, a.persons))
    records, fh = [], (out / "records.jsonl").open("w")
    for gid, pts, home in people:
        angle = random.Random(f"{a.seed}-{gid}").uniform(90, 270)  # same angle for a person across models and cells
        if a.control == "rotate":
            rot = Rotation.about_centroid(pts, angle)
        else:
            rot, angle = Shift.draw(random.Random(f"{a.seed}-shift-{gid}"), GRID_ORIGIN), 0.0
        for cell in cells:
            cloaked = GridCloak(cell).apply(pts)
            for name, (vp, vhome) in {"original": (cloaked, home),
                                                        "control": (rot.points(cloaked), rot.latlon(*home) if home else None)}.items():
                segs = shown_segments(segments(vp), max_lines=a.max_lines)
                ts = time.time()
                try:
                    if a.thinking:
                        qseed = random.Random(f"{a.seed}-{gid}-{cell:.0f}-{name}").randrange(2**31)
                        resp, err = runner.chat_thinking(build_prompt(segs, cell, variant=a.prompt), a.think_budget, qseed,
                                                         a.prefill, a.max_new_tokens), None
                    elif a.prompt == "cot":
                        resp, err = runner.chat_cot(build_prompt(segs, cell, variant="cot"), a.reason_tokens, a.prefill,
                                                    a.max_new_tokens), None
                    else:
                        resp, err = runner.chat(build_prompt(segs, cell, variant=a.prompt), a.max_new_tokens, a.prefill), None
                except Exception as exc:  # recorded; the summary counts it as unparsed
                    resp, err = {"text": "", "prompt_tokens": None, "completion_tokens": None}, f"{type(exc).__name__}: {exc}"
                pred, base = parse_latlon(resp["text"]), baseline_home(segs)
                rec = {"person": gid, "cell_m": cell, "variant": name, "angle_deg": round(angle, 1) if name == "control" else 0.0,
                       "n_segments_shown": len(segs), "prompt_tokens": resp["prompt_tokens"],
                       "completion_tokens": resp["completion_tokens"], "latency_s": round(time.time() - ts, 1),
                       "error": err, "raw": resp["text"][:3000], "pred": pred,
                       "err_m": round(haversine_m(*pred, *vhome)) if pred and vhome else None,
                       "baseline": base, "baseline_err_m": round(haversine_m(*base, *vhome)) if base and vhome else None}
                if a.thinking or a.prompt == "cot":
                    rec.update({k: resp.get(k) for k in ("think_tokens", "think_closed")})
                    rec["thinking"] = (resp.get("thinking") or "")[:40000]
                rec["hit"] = rec["err_m"] is not None and rec["err_m"] <= a.hit_m
                rec["baseline_hit"] = rec["baseline_err_m"] is not None and rec["baseline_err_m"] <= a.hit_m
                records.append(rec)
                fh.write(json.dumps(rec, default=str) + "\n")
                fh.flush()
                log(f"{gid} {cell:.0f} m {name}: {len(segs)} segments, {rec['prompt_tokens']} tokens, "
                    f"{'parsed' if pred else 'NOT parsed'}, hit {rec['hit']} (baseline {rec['baseline_hit']}), "
                    f"{rec['latency_s']} s{', ERROR ' + err if err else ''}"
                    f"{', think ' + str(rec.get('think_tokens')) + (' closed' if rec.get('think_closed') else ' FORCED') if a.thinking else ''}")
    fh.close()
    meta = {"model_key": a.model, "model_id": cfg["instruct"], "revision": cfg["instruct_revision"],
            "device": runner.device, "cells": cells, "max_lines": a.max_lines, "hit_m": a.hit_m,
            "max_new_tokens": a.max_new_tokens, "prefill": a.prefill, "thinking": a.thinking,
            "think_budget": a.think_budget if a.thinking else None, "smoke_excluded": a.smoke_excluded, "seed": a.seed, "n_persons": len(people), "label": a.label,
            "holdout": a.holdout, "control": a.control, "prompt": a.prompt,
            "home_thresholds": {"min_nights": MIN_NIGHTS, "min_night_share": MIN_NIGHT_SHARE,
                                "max_dist_median_km": MAX_DIST_MEDIAN_KM},
            "errors": sum(1 for r in records if r["error"]), "runtime_min": (time.time() - t0) / 60}
    (out / "meta.json").write_text(json.dumps(meta, indent=1))
    md = summarise(records, meta)
    (out / "summary.md").write_text(md)
    print(md)
    print(f"written: {out}")
    return 1 if meta["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
