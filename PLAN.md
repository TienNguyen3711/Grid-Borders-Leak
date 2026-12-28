# Paper 6 codebase plan

Source of the design: `Material/Auditing Privacy Claims on Public Trajectory Benchmarks in the LLM Era.docx`
(package `Material/_reading/auditing_privacy_claims_on_public_trajectory_benchmarks_in_the_llm_era/`).
Section numbers (§) and SQ1-SQ4 / N1-N5 refer to that document.

## Decisions (2026-11-24)
- New git repository for Paper 6 (the old `.git` was a copy of Paper 5's repo; its history lives in Paper 5).
- LLMs run locally with Hugging Face `transformers` (log-probabilities are needed for Min-K% and CoDeC).
- Models (`configs/models.yaml`): OLMo 2 13B, Llama 3.1 8B, Gemma 3 12B, Qwen3 14B; base + instruct each.
- LM Studio vs transformers (tested 2026-11-24 on the local LM Studio server with Qwen3 4B):
  `/v1/completions` returns `"logprobs": null` and ignores `echo`; `/v1/chat/completions` returns log-probabilities
  for generated tokens only. LM Studio therefore cannot score given text, so Min-K% and CoDeC must run in transformers.
- All reported numbers (SQ1-SQ4) come from transformers on the same pinned bf16 checkpoints. Reason: LM Studio serves
  third-party GGUF/MLX quantisations (often 4-8 bit) that may memorise differently, may lack base variants, and cannot be
  pinned to the original Hugging Face revision; SQ2 interprets attacker success through SQ1 contamination, so both must
  use the same weights. LM Studio is used only to prototype SQ2 attacker prompts; its outputs never enter the paper.

## Step 0: open items before experiments
- [ ] Approve and run the model downloads (Llama and Gemma: accept the Hugging Face licences first); pin revisions.
- [ ] Create the Python environment from `requirements.txt` and pin versions.
- [ ] Training cutoff of OLMo 2 13B; check Meta's own Llama 3.1 card; Qwen3 cutoff has no official source.
- [ ] Proposal inconsistency: main RQ says "two DP, two non-DP", Scope says "2-3 DP". Decide.
- [ ] Post-cutoff controls (§5.2 ii): every local dataset predates all four cutoffs (GeoLife, T-Drive 2008; Foursquare 2012-13; Porto; Gowalla). Find a post-cutoff mobility dataset or drop control (ii).
- [ ] Public code for the mechanisms: DPT, AdaTrace, LDPTrace (PrivTrace as fallback), a trajectory k-anonymity method. Pin commits.
- [ ] Missing sources: Min-K% (Shi et al., ICLR 2024), Adversary Instantiation (Nasr et al., S&P 2021), Li 2026 (agentic deanonymizers), "The long road to trajectory privacy" (2025); replace the two mis-saved PDFs ("What is the Cost of DP...", "A Dual Perspective...").
- [ ] Optional, needs approval (sends public dataset strings to an external API): infini-gram lookup of GeoLife/T-Drive strings in Pile, Dolma and OLMo-mix-1124.

## Data on disk (`data/`, git-ignored)
- GeoLife 1.3: 182 users, 18,670 `.plt` files (6 header lines, then `lat,lon,0,alt_ft,days,date,time`).
- T-Drive: 10,357 taxi files (`id,datetime,lon,lat`; note lon before lat).

## 1. Shared infrastructure
- [ ] `data_io`: loaders, cleaning (Beijing bounding box, speed filter, duplicates), trip segmentation, stay points, seeded subsets with a hash manifest.
- [ ] `serialize`: original formats and neutral formats.
- [ ] `controls`: translation / rotation, tests that statistics are preserved, plausibility check.
- [ ] `llm`: generation + per-token log-probabilities, cache, seeds, model metadata in every result.
- [ ] Experiment configs in `configs/`, dated outputs in `results/`, offline unit tests in `tests/`.

## 2. Phase 1, SQ1: contamination (`contamination/`)
- [ ] Row completion from random starts; exact line match, haversine error (m), timestamp match; original vs control.
- [ ] Min-K% prob and CoDeC on the same pairs.
- [ ] Format vs coordinate memorisation (PLT header lines vs coordinate lines).
- [ ] Paired permutation / bootstrap tests, multiple-comparison correction.
- [ ] Pilot: one model, about 200 snippets, to size runtime and effect before the full run.
- SQ1 analysis plan, fixed 2026-11-24 before any SQ1 model run (`contamination/sq1.py`):
  - Unit: a snippet = 20 consecutive verbatim data lines from one file (GeoLife PLT, T-Drive txt), files drawn
    uniformly at random with a fixed seed, random offset. Control = the same snippet with coordinates rotated about
    its centroid (angle U(90, 270)), decimals and all other fields kept.
  - Measures per snippet: mean token log-prob, Min-K% (k = 20%), CoDeC delta (1 in-context snippet from the same
    set, first 10 tokens ignored, averaged over 2 contexts in the pilot, 5 in the full run as in the paper), and
    row completion of line 16 from lines 1-15 (exact line, exact coordinates, error in metres).
  - Primary tests per model x dataset, original vs control: (1) paired permutation on Min-K% difference,
    (2) McNemar on CoDeC indicator (delta < 0) [replaced 2026-12-09 by a paired permutation on the CoDeC delta; see
    the amendment after the CONFIRMATORY settings], (3) McNemar on exact-coordinate completion. Holm correction over
    4 models x 2 datasets x 3 tests = 24 tests, alpha 0.05. Everything else (mean log-prob, error, header probe,
    duplicated-file stratum) is descriptive.
  - Evidence of memorisation = original more likely than control (Min-K% higher, CoDeC share higher, more exact
    coordinates). A null result is reported as "no memorisation detected for this model and test", not absence.
  - Pilot runs are labelled exploratory and are not part of the Holm family; the full run uses new seeds.
  - Ground-truth check: for OLMo 2, look up sampled snippets in OLMo-mix-1124 (infini-gram; needs approval to send
    dataset strings to the API).
- SQ1 plan AMENDMENT 2026-11-24, made before any target-model run, from a negative-control calibration with GPT-2
  (`results/20261124_sq1_calibration_gpt2_*`, 100 snippets per dataset, CoDeC off):
  - The rotation control is biased: GPT-2 scores originals higher than rotated controls on both datasets
    (GeoLife mean log-prob diff 0.062, Min-K% 0.160, both p = 0.0001). Cause: GeoLife coordinate strings have 4-13
    decimals, repeating tails (...3333333) and no trailing zeros; rotation and float arithmetic destroy that
    structure, which any model can exploit in context. Float translation by 1-3 km still biased (0.013, p = 0.002).
  - New primary control: exact decimal translation by k * 0.0001 deg per axis (k uniform in 1..9, random sign;
    10-100 m), decimals and all digits after the 4th decimal kept, GeoLife trailing zeros stripped as in the data.
    GPT-2: GeoLife mean log-prob diff 0.004 (p = 0.09), T-Drive 0.0015 (p = 0.42).
  - Placebo: a second independent translation (control2); control vs control2 must show no difference
    (GPT-2: all p > 0.3). A memorisation finding requires original vs control AND a null placebo.
  - Residual GPT-2 GeoLife Min-K% diff (0.031, p = 0.003) goes with unequal token counts (equal in 14/100 pairs;
    GPT-2 BPE merges digit strings by frequency). With the OLMo 2 and Qwen3 tokenizers token counts are equal in
    96/100 GeoLife and 100/100 T-Drive pairs. Report the equal-count share per run; sensitivity analysis on
    equal-count pairs only.
  - Rotation stays the control for SQ2 (cloaked cell centres are re-generated, so no digit structure survives).
- SQ1 pilot, Llama 3.1 8B (2026-11-25, exploratory, `results/20261125_sq1_llama31_8b/`, 68.7 min on MPS):
  originals slightly more likely than translated controls on mean log-prob and Min-K% (GeoLife Min-K% diff 0.0069,
  p = 0.02; T-Drive 0.0135, p = 0.0001; about 0.003 nats per token), placebo null on both; CoDeC and row completion
  show no difference; header probe shows no format memorisation (the two "hits" copy or extrapolate the prompt).
  Placebo CoDeC delta on T-Drive is not null (p = 0.002): CoDeC with 2 contexts may be too noisy; check before
  relying on it. Open alternative to memorisation: real points lie on Beijing roads and 10-100 m shifts move them
  off, so a model that knows the road network could prefer originals without having seen the datasets; the
  placebo cannot separate the two (both controls are shifted).
- Ground-truth check, OLMo-mix-1124 (2026-11-25, approved by the author; `contamination/infinigram.py`,
  `results/20261125_infinigram_olmo_mix/`; index `v4_olmo-mix-1124_llama`; query strings git-ignored):
  - Line 16 of each of the 200 pilot snippets: 0/100 GeoLife and 0/100 T-Drive original lines found, also 0 for the
    coordinate pair alone (controls 0 as expected). One-sided 95% upper bound on the share of rows in the corpus,
    for snippets drawn as in the plan: 3.0% per dataset.
  - Single coordinate values: originals and controls match equally often (GeoLife 22 vs 23 of 200 values, T-Drive
    117 vs 122), i.e. chance matches inside other numbers, no excess for real values.
  - The full 6-line PLT header occurs once, in a pptk tutorial page that quotes 3 data lines of user 010
    (heremaps.github.io/pptk/tutorials/viewer/geolife.html, Common Crawl 2019); "Geolife trajectory" occurs 23 times.
  - Reading: GeoLife and T-Drive rows are not in OLMo 2's pretraining corpus beyond documentation quotes. If OLMo 2
    shows the same original > control effect as Llama, the effect is not row memorisation (road-network plausibility
    or another artefact of the control). Limit: dolmino-mix-1124 (mid-training) is not indexed.
- Pilots OLMo 2 13B and Qwen3 14B (2026-11-25, exploratory, first control version): T-Drive original > control
  on all three models with nearly the same size (Min-K% diff: Llama 0.0135, OLMo 0.0140, Qwen 0.0129; all
  p = 0.0001; placebo null). OLMo's corpus does not hold the T-Drive rows (above), so this is a control artefact,
  not memorisation. GeoLife: OLMo and Qwen show no difference (Min-K% p = 0.95, 0.91); Qwen's GeoLife placebo is
  not null (Min-K% 0.0023, p = 0.017), to watch.
- SQ1 control AMENDMENT 2026-11-25 (exploratory pilots only; before any confirmatory run): the T-Drive
  translation kept the original number of decimals, which wrote trailing zeros that the data never has (5/200 and
  2/200 line-16 control values vs 0/200 originals; 0.14% of 1.38 M raw T-Drive values end in 0) and rounded
  values with fewer than 4 decimals (about 1% of T-Drive values), breaking the exact increments. Both controls
  share the artefact, so the placebo could not see it. Fix (`serialize/snippets.translate`, test
  `test_tdrive_no_trailing_zeros_no_rounding`): exact Decimal sum, trailing zeros stripped for both sources.
  GeoLife output is unchanged (all values have >= 4 decimals). Reruns: Gemma both sources, Llama / OLMo / Qwen
  T-Drive only (`results/20261125_sq1_*_ctrlv2*`). Lesson for the placebo: two controls made by the same procedure
  share its artefacts; the ground-truth model (OLMo + infini-gram) is the check that caught this one.
- Pilot reruns with the fixed control (2026-11-25, exploratory, `results/20261125_sq1_*_ctrlv2*`; 174.7, 35.6,
  61.5, 88.1 min for Gemma both sources and Llama / OLMo / Qwen T-Drive). Min-K% diff original - control:
  - T-Drive: Llama 0.0015 (p = 0.66), Gemma 0.0019 (0.25), OLMo 0.0013 (0.76), Qwen 0.0020 (0.24); all placebos
    null. The first-version T-Drive effect is gone in every model, OLMo included: the artefact explained it.
  - GeoLife (control unchanged): Llama 0.0069 (p = 0.02), Gemma 0.0025 (0.06), OLMo -0.0007 (0.95), Qwen 0.0002
    (0.91). Placebo null except Qwen (0.0023, p = 0.017).
  - Equal-token-count pairs only (T-Drive now 51-57/100, since stripped zeros shorten some controls; GeoLife
    91-96/100): same picture; Llama GeoLife 0.0070 (p = 0.027), Gemma GeoLife 0.0028 (p = 0.045), all T-Drive
    p >= 0.10.
  - CoDeC and row completion: no difference in any model or dataset.
  - Reading: no memorisation detected in any of the 4 models on either dataset with the pilot's power. Two small
    GeoLife signals (Llama, Gemma; closed training data) and none in OLMo (whose corpus lacks the rows) fit either
    weak memorisation or chance; none would survive the Holm correction over 24 tests. They set the size of the
    confirmatory run, which uses new seeds and 5 CoDeC contexts.
  - [x] n per model x dataset for the confirmatory run (decided 2026-12-05, author asked for a larger sample):
    n = 500 snippets per model x dataset (pilot 100), new seed, 5 CoDeC contexts. Basis: paired Min-K% diffs of the
    pilots (sd 0.013-0.033; OLMo GeoLife 0.110 from broad spread, not single outliers). At alpha = 0.05/24 (Holm's
    strictest step), two-sided, n = 500 gives 80% power for a standardised effect dz >= 0.175; the two pilot GeoLife
    signals are dz 0.23 (Llama) and 0.19 (Gemma). T-Drive pilot effects (dz <= 0.12) would still be missed, which
    is the intended reading: too small to matter. Runtime at the pilots' rate (0.34-1.04 min per snippet with 2
    contexts) is about 6-17 h per model before the extra CoDeC contexts; measure on the first model and re-estimate.
    - [ ] Before the run: exclude the pilot snippets' files from the confirmatory sample (a new seed alone can
      redraw them).
    - Runtime work (2026-12-05; check runs in the session scratchpad, 5 snippets per source x 4 models, 5 CoDeC
      contexts, not data). Batching the three variants' generation and the CoDeC contexts was tried and dropped:
      saving 0-18%, and bf16 batch arithmetic changed greedy digits in 1/30 (Llama, OLMo) to 10-12/30 (Gemma, Qwen)
      completions, which would make the exact-coordinate test depend on batch layout. Kept: generation stops at the
      newline (`continue_line(stop_at_newline=True)`; `--no-early-stop` = pilot path). Check: Min-K%, mean log-prob,
      CoDeC and all 120 completions identical to the pilot path on all 4 models. Seconds per snippet (GeoLife /
      T-Drive): Llama 22.6 / 16.7, OLMo 45.0 / 31.5, Gemma 92.4 / 55.6, Qwen about 85 / 59 (no gain for Qwen;
      run-to-run noise about 10%). n = 500 per source: Llama 5.5 h, OLMo 10.6 h, Gemma 20.6 h, Qwen about 20 h;
      total about 57 h (pilot path about 63 h). CoDeC's 5 context passes are now the largest cost.
    - Found in the same check: with digit-by-digit tokenizers (Gemma 3, Qwen3) a GeoLife line is longer than the
      48 generated tokens, so the completion stops inside the date field (0/5 complete lines; Llama and OLMo 5/5).
      Coordinates come first, so the exact-coordinate test is unaffected; the descriptive exact-line rate is always
      0 for Gemma and Qwen on GeoLife, pilots included.
      - [x] Decided 2026-12-07 (author, after talking with the supervisor: run the confirmatory SQ1): option (a),
        `--max-new-tokens 96` in the confirmatory run.
- SQ1 CONFIRMATORY run settings (fixed 2026-12-07, before it starts): `contamination.sq1 --n 500 --seed 1
  --codec-seeds 5 --max-new-tokens 96 --exclude-runs <all 13 pilot and calibration run folders>` per model, early stop on, translate
  control + placebo, label "CONFIRMATORY". Output `results/<date>_sq1conf_<model>/`. Analysis as fixed on 2026-11-24
  and amended 2026-11-25 (Holm over the 24 primary tests; placebo must be null; equal-token-count sensitivity).
- AMENDMENT 2026-12-09 (author's approval, during the confirmatory run; Llama and OLMo done, Gemma and Qwen
  running): primary test (2) changes from McNemar on the CoDeC indicator (delta < 0) to a two-sided paired
  permutation on the per-snippet CoDeC delta (original - control), the same test as (1). Holm family unchanged:
  24 tests, alpha 0.05.
  - Reason: the indicator is degenerate on these data. In-context data always raises the log-prob, so the share
    with delta < 0 is 0.0-0.2% in every condition (Llama and OLMo confirmatory, both datasets, original, control
    and placebo; every pilot with CoDeC on: 30 table rows checked). McNemar then has at most 2 discordant pairs
    and p >= 0.5 by construction, so the test has no power and cannot detect anything. This is a design flaw that
    existed before any run, not a result.
  - Disclosure: the decision was made after the delta-based p-values for Llama and OLMo were visible in the
    summaries (Llama GeoLife p = 0.95; OLMo GeoLife p = 0.73, T-Drive p = 0.14; all far from any Holm threshold),
    so it is a post-hoc amendment and the paper must report it as such, with the indicator McNemar kept as a
    descriptive row. The reason for the change is the 0% share, which does not depend on those p-values.
  - Direction: under CoDeC (Zawalski et al. 2025) seen data gains less from context, so evidence of memorisation
    = original delta lower than control delta. The test stays two-sided; a significant difference in the other
    direction is reported as a control artefact, not as memorisation.
  - No code change: `contamination/sq1.py` already reports this test as the "CoDeC delta (mean)" row of every
    summary.md; the final Holm table takes that row for test (2).
- SQ1 CONFIRMATORY results (2026-12-11; queue finished 01:35; `results/20261207_sq1conf_<model>/summary.md`;
  Holm table `analysis/sq1_holm.py` -> `results/20261211_sq1conf_holm/summary.md`; runtimes 473, 844, 1458, 1504 min
  for Llama, OLMo, Gemma, Qwen; n = 500 per model x dataset, no errors):
  - 24 primary tests (Min-K% permutation, CoDeC delta permutation, McNemar exact coordinates): none significant
    after Holm (all adjusted p = 1.00); smallest unadjusted p = 0.054 (Qwen T-Drive Min-K%, original LOWER than
    control). Min-K% effects |dz| <= 0.086, most of them negative (original less likely than control).
    Exact-coordinate hits original vs control: GeoLife 16-17 vs 17-18 of 500, T-Drive 76-83 vs 75-86 of 500.
  - The pilot GeoLife signals (Llama dz 0.23, Gemma 0.19) do not replicate: Llama dz 0.022 (p = 0.62), Gemma -0.045
    (p = 0.31).
  - Placebo (control vs control2): all 24 comparisons null, smallest p = 0.10.
  - Equal-token-count pairs (GeoLife 461/500, T-Drive 284-290/500): same picture; one nominal p < 0.05 (OLMo T-Drive
    Min-K% -0.0036, p = 0.029, original lower, opposite to memorisation; sensitivity analysis, not in the Holm family).
  - CoDeC share delta < 0: 0.0-0.2% in all 16 condition rows of the four runs (confirms amendment 2026-12-09).
  - Descriptive: Qwen T-Drive mean log-prob diff -0.0003 (p = 0.018), original lower.
  - Reading: no memorisation of GeoLife or T-Drive rows detected in any of the four models by any primary test,
    with 80% power for dz >= 0.175 per test. Consistent with the OLMo 2 corpus check (0/200 rows).
- SQ1 confirmatory corpus check (2026-12-12, `results/20261212_infinigram_olmo_mix_conf/summary.md`, index
  v4_olmo-mix-1124_llama, 5003 queries, 0 failed): line 16 of all 1000 confirmatory snippets: 0 hits for original,
  control and control2 lines; coordinate pairs 0/500 GeoLife, 2/500 T-Drive originals, both invalid fixes
  ("0.0,0.0", "7.0,0.0") that match generic text; controls 0. One-sided 95% bound 0.6% per dataset. Format probes:
  "Geolife trajectory" 23, PLT header line 5: 3, full header 1. Index excludes dolmino-mix-1124. Written into
  main.tex Section 4.2 and 3.5.
- Runner memory (2026-11-25): Gemma 3 12B ran the MPS GPU out of memory at snippet 13. `token_logprobs` now converts
  only the scored rows of the logits to float32 and frees the MPS cache after each call (values identical to the
  previous code, checked on the tiny test model). Gemma is rerun; Llama and the running OLMo pilot used the old
  code, which gives the same numbers.

## 3. Phase 2, SQ2: attacks on non-DP protection (`mechanisms/`, `attacks/`, `analysis/`)
- [ ] Spatial cloaking (grid generalisation) and trajectory k-anonymity.
- [ ] LLM home/work inference (hit = within r m of the stay point) and trajectory-user linking; classical baselines.
- [ ] Mixed-effects logistic regression, random effect per user; report a difference, not a causal effect.
- Pilot 2026-11-24 (`results/20261124_sq2_pilot_pilot-qwen3-4b/`, Qwen3 4B on LM Studio, 10 users, NOT paper data):
  the pipeline runs end to end (20/20 calls, 20/20 answers parsed, about 2.5 min). Two design issues found:
  - [x] Rotating before cloaking changes which points share a grid cell, so original and control can differ in the
    records shown (e.g. user 001: 210 vs 196 segments). Fixed (approved 2026-11-24): cloak first, then rotate the
    cloaked output. Rerun `results/20261124_sq2_pilot_v2_cloak_then_rotate/`: prompt token counts now identical for
    every original/control pair; the baseline error is identical for every pair.
  - [x] Cross-user duplicate check added (`data_io/duplicates.py`). Full scan
    `results/20261124_geolife_duplicates/report.md`: 41 user pairs share identical raw (date, time, lat, lon) points,
    36 of them for >= 1% of either user (52 users involved); 821 PLT files are byte-identical across users. Several
    users are fully contained in another (e.g. 124 in 010, 070 in 013, 088 in 011, 127 in 012, 156 in 153, 109 in 101;
    055/075, 058/059, 069/129, 057/094/150 near-identical). A point held by three users is credited only to the pair
    with its first holder.
  - [x] Duplicate policy (a), approved 2026-11-24: users sharing at least one identical raw point are merged into
    one person (connected components; `data_io/user_groups.py` -> `configs/geolife_user_groups.json`,
    `geolife.load_group`). 182 users -> 144 persons; 17 groups have more than one user. At the >= 1% threshold it
    would be 147 persons. The unit for user-level adjacency (SQ3), trajectory-user linking and the per-person random
    effect is the group.
  - [ ] Group g056 has 19 users and 6,871,175 points (about 30% of all distinct points). It is the conservative unit
    for adjacency, but it is unlikely to be one person: its home ground truth is not a single home. Decide for SQ2
    home inference: exclude g056 (`--max-members`), or keep it only for SQ3.
  - [ ] Report the duplicate finding in the paper's data section (benchmark property, relevant to N1 and SQ3).
  - Pilot v3 on groups (`results/20261124_sq2_pilot_v3_user_groups/`, 4B model, 10 persons, 20/20 calls OK):
    LLM hits 5/10 original vs 8/10 control; baseline 8/10 both.
  - [x] Home ground-truth quality: g010 (= 010; 124 is contained in it) got a home on the southern edge of the Beijing box, about
    71 km from the cell every attacker picks. Cause: `detect_stays` let one stay span recording gaps of any length
    (two fixes 8 days apart became a 208 h stay with 64.5 night hours). Fixed: a stay never spans a gap > 36 h.
    Quality checks added (`staypoints.assess_home`, thresholds fixed before the run): nights >= 3, night share >= 0.5,
    home <= 30 km from the data median. Report `results/20261124_home_quality/report.md`: 58 of 144 persons pass
    (51 with >= 20,000 points); failures: too few nights 46, night share 25, no night stays 16, no points in the
    Beijing box 3, distance 1 (g010, which also fails night share 0.34). g056 fails night share (0.46), as expected
    for a 19-user group. Narrow failures: g007 0.496, g004 0.43 (3 merged users).
  - [x] Home thresholds raised (decided 2026-12-05 at the author's request, before any SQ2 run with the chosen
    models; after seeing the distribution of the quality measures over the 144 persons, not any attack outcome
    with these rules): nights >= 5 (was 3), night share >= 0.6 (was 0.5), distance <= 30 km unchanged
    (`staypoints.MIN_NIGHTS`, `MIN_NIGHT_SHARE`). Report `results/20261205_home_quality/report.md`: 39 of 144 persons
    pass (failures: too few nights 61, night share 44, no night stays 16, outside Beijing box 3, distance 1).
    Sensitivity (persons passing, distance <= 30 km): nights 3/5/7/10 x share 0.5 -> 58/48/42/33; x share 0.6 ->
    46/39/34/26. Fewer persons is the cost of a cleaner ground truth: SQ2 power has to come from repeated paired
    trials per person (models x mechanisms x original/control) in the mixed-effects model, not from more persons.
    Pilots v1-v3 used the old stay rule and unfiltered homes; rerun before any SQ2 decision.
  - Observation (4B model only): every LLM miss > 1 km was a cell listed in the prompt, mostly a frequently listed
    one (36-57 times), not the night-time cell. Prompt or model size, to revisit with the chosen models.
- SQ2 RUN 1 analysis plan (fixed 2026-12-07, before any SQ2 run with the paper's models; author asked to run SQ2
  after talking with the supervisor). Code `attacks/sq2.py`, transformers on the pinned instruct checkpoints.
  - Persons: the 39 whose home passes the raised thresholds (g056 fails them, so it is out of home inference).
  - Mechanism: grid cloaking, cells 250, 500 and 1000 m (trajectory k-anonymity is not implemented yet; later run).
  - Attacker: each instruct model through its own chat template, greedy, Qwen3 thinking off
    (`enable_thinking=False`); the answer is prefilled with `{"lat": ` for every model and continues for at most 32
    tokens (smoke test, 2 persons, before any run: Llama 3.1 8B Instruct ignored "JSON only" and, even with 512
    tokens, copied records or wrote code, so coordinates "parsed" from its text were copied inputs; the other three
    answered with bare JSON; with the prefill all four gave parseable JSON, 24/24); prompt as in the pilots; the most recent 100 segments of >= 10 min (OLMo 2 Instruct
    has 4096 positions; 100 lines is about 3,800 tokens; the pilots showed 250). An unparsed answer is a miss.
  - Control: the cloaked trajectory rotated about the person's centroid (cloak first, then rotate), angle
    U(90, 270) from seed 7 per person, the same for every model and cell; the ground-truth home is rotated alike.
  - Outcome: hit = error <= 1 km; error in metres descriptive. Baseline: cell with the most night-time hours.
  - Primary tests: per model x cell, exact McNemar on hits, original vs control; Holm over 4 x 3 = 12 tests,
    alpha 0.05. Secondary: LLM vs baseline on the original (McNemar, descriptive); a pooled mixed-effects logistic
    model (hit ~ variant + model + cell, random intercept per person) after the run.
  - Power: 39 pairs detect only large differences (McNemar needs most discordant pairs on one side); a null is
    "no difference detected", not equality.
  - Reading: SQ1 found no row memorisation, so an original > control difference would not come from memorised rows;
    candidates are knowledge of Beijing's geography (real homes sit in residential blocks, rotated homes may land in
    parks, water or roads) or artefacts of the rotation. Report both directions.
- SQ2 RUN 1 results (2026-12-07/08, `results/20261207_sq2_<model>/summary.md`; 19, 33, 53, 48 min for Llama, OLMo,
  Gemma, Qwen; 936/936 answers parsed, no errors):
  - Original vs control (12 primary tests): no difference detected; smallest p = 0.0625 (Gemma, 1000 m), so none
    survives Holm. Discordant pairs orig-only / ctrl-only summed over the 3 cells: Llama 8 / 11, OLMo 16 / 16,
    Gemma 9 / 14, Qwen 2 / 15. Where there is a tilt it favours the control, the opposite of memorisation; the cells
    share persons, so these sums are not independent tests. To check in the pooled mixed-effects model.
  - LLM vs night-time baseline (original): the baseline wins in every model and cell (baseline 34-36/39 hits; LLM
    Llama 22-24, OLMo 15-17, Gemma 23-25, Qwen 24-25; McNemar p <= 0.023 in all 12). With this prompt and no
    reasoning (prefilled JSON, Qwen3 thinking off) the LLMs are weaker attackers than a one-line heuristic.
  - The baseline gives identical results on original and control in every cell (rotation keeps the geometry), a
    check that the control preserves task difficulty.
  - [x] Pooled mixed-effects logistic model (secondary analysis), run 2026-12-13 (`analysis/sq2_mixed.py` + `.R`,
    lme4 2.1.0 in R 4.5.3, installed from CRAN with the author's approval; `results/20261213_sq2_mixed/summary.md`).
    hit ~ variant + model + cell + (1 | person), 936 queries, 39 persons, Laplace (nAGQ 25 gives the same):
    OR original vs control 0.71, profile 95% CI [0.50, 1.01], LRT chi2 = 3.56, df 1, p = 0.059; person random
    intercept SD 2.40 (logit); OLMo vs Llama OR 0.23 (p < 0.001). No difference detected; the point estimate favours
    the control (hits 265 original vs 286 control of 468). Exploratory, not planned: variant x model LRT p = 0.36;
    per-model OR Llama 0.83, OLMo 1.00, Gemma 0.73, Qwen 0.42 [0.20, 0.86] (Wald p = 0.018, unadjusted).
  - [x] Decided 2026-12-14 (author: "Chạy attacker có suy luận cho SQ2"): reasoning attacker = SQ2 RUN 2.
- SQ2 RUN 2 analysis plan, reasoning attacker (fixed 2026-12-14, before any query on the 39 study persons).
  Code `attacks/sq2.py --thinking` + `Runner.chat_thinking`.
  - Attacker: Qwen3-14B, the same pinned instruct revision (40c0698), thinking mode on. Only Qwen3: it is the
    only one of the four with a native reasoning mode; OLMo 2 Instruct's 4096 positions leave no room for a chain of
    thought after a 3,800-token prompt; prompting Llama and Gemma to reason would change the prompt (not run).
  - Unchanged from run 1: the 39 persons, cells 250/500/1000 m, prompt, 100 segments, rotation seed 7, prefill
    `{"lat": ` (now after the thinking block), hit = error <= 1 km, unparsed = miss, night-time baseline.
  - Decoding: the thinking block is SAMPLED with the model card's thinking-mode settings (temperature 0.6,
    top-p 0.95, top-k 20; the card says not to use greedy decoding in thinking mode: degradation and endless
    repetition), seed per query from "7-<person>-<cell>-<variant>", one sample per query. At most B thinking tokens;
    if </think> has not appeared, it is appended (budget forcing). The answer after the prefill is greedy, 32 tokens.
  - Budget B, fixed by a smoke test on persons OUTSIDE the study (home fails the quality checks, >= 20,000 points;
    no ground truth, no hits computed), before any query on the 39: B = the smallest of 2048 / 4096 / 8192 at which
    >= 90% of the smoke thinking blocks close by themselves, provided the projected run (234 queries) takes <= 36 h;
    otherwise the largest B that fits 36 h, and the forced-close rate is reported.
  - Primary tests: per cell, exact McNemar on hits, original vs control; Holm over 3 tests, alpha 0.05 (a separate
    family from run 1's 12). Secondary, descriptive: thinking vs run-1 Qwen3 without thinking on the original
    (McNemar per cell); LLM vs baseline on the original (McNemar per cell); forced-close rate; thinking length.
  - Reading: sampling adds noise to each answer, the same for original and control. A thinking attacker still below
    the baseline would show that run 1's weakness is not only the missing reasoning, for this model and prompt.
  - [x] Smoke test done 2026-12-14 (`results/20261214_sq2_think_smoke`, 4 excluded persons, 500 m, B = 8192):
    8/8 thinking blocks closed by themselves; thinking tokens 720 / 1205 / 1377 / 1721 / 1885 / 2387 / 4997 / 7587;
    self-closed share at B = 2048: 62.5%, 4096: 75%, 8192: 100%. Mean latency 362 s/query -> projected 234 queries
    = 23.5 h (<= 36 h). Rule gives **B = 8192**. Fixed before any query on the 39 study persons.
  - [x] Run 2 done 2026-12-15 09:26 (`results/20261214_sq2_think_qwen3_14b`, 234 queries, 0 errors, 21.2 h).
    Primary: original vs control hits 35/37, 31/35, 34/34 (250/500/1000 m); McNemar p = 0.625 / 0.125 / 1.000,
    Holm 1.000 / 0.375 / 1.000; no test significant. Secondary: vs run-1 Qwen3 on the original 35 vs 24, 31 vs 25,
    34 vs 25 (p = 0.0034 / 0.070 / 0.0039, descriptive); vs baseline 35/36, 31/34, 34/35 (p = 1.00 / 0.375 / 1.00).
    Forced close 7/234 (3.0%); thinking tokens median 1890, IQR 1367-3010, max 8192. Analysis: `analysis/sq2_run2_analysis.py`,
    output `analysis.txt` next to the results.

## 4. Phase 3, SQ3: epsilon auditing (`mechanisms/`, `audit/`)
- [x] Uniform wrapper `run(dataset, epsilon, seed)` for 2-3 DP implementations (2026-12-15, `mechanisms/dp/`):
  LDPTrace, PrivTrace, AdaTrace at the commits in `configs/mechanisms.yaml`; DPT has no public code -> PrivTrace.
  Authors' code not edited (LDPTrace: main.py functions via ast; PrivTrace: main.py steps in process, `np.int = int`
  shim; AdaTrace: built from src with JDK 17, own driver, shipped .class files unused, commons-math3 SHA-1 checked).
  Added cvxpy, networkx, matplotlib to the venv with the existing pins as constraints (no pinned package changed).
- [ ] Neighbouring datasets: canary trajectory (trajectory level), one user removed (user level); LDPTrace needs a local-DP neighbour definition.
- [ ] Distinguisher score on the outputs; threshold chosen on held-out runs.
- [ ] Epsilon lower bound from Clopper-Pearson (95%) bounds on FPR / FNR, about 500-1000 runs per setting.
- [x] Self-checks (2026-12-15, `audit/`, `results/20261215_sq3_selfcheck`, 500 audits per row): correct Laplace
  exceeds its true eps in 0-1.2% of audits (<= 5% required); the 2eps bug is detected in 88-100%; median eps_LB of
  the correct mechanism 0.27-3.29 for eps 0.5-4. Ceilings 4.91 (N=500) / 5.60 (N=1000) confirmed; with Bonferroni
  over 12 settings they fall to 4.39 / 5.08.
- [x] One run per mechanism measured (2026-12-15, `results/20261215_sq3_timing`, provisional D = 20 persons, 1506
  trajectories, 60 s thinning): LDPTrace 0.24 s, PrivTrace 5.4 s, AdaTrace 0.13 s per run; 4000 runs per setting
  = 0.3 / 6.0 / 0.15 h on one core. N is fixed only after D is fixed.
- Open decisions before the audit (author), found while wrapping the released code:
  - [ ] Grid border: all three take the min/max of the input data (not private; a canary outside the box moves the
    grid). Audit as released, with a fixed public border (Beijing box), or both? Wrappers support both.
  - [ ] Output size: all three output |D| trajectories by default, which reveals |D| under add/remove neighbours.
    The pre-specified score (share of output in canary cells) does not use the count; fix n_out or report as is?
  - [ ] LDPTrace local view: a user sends min(len, max_len) - 1 transition reports, so the number of reports
    reveals the (capped) length. May the test see it? With the grid default (6 x 6) and the public Beijing box a
    cell is ~30 km wide; use the papers' parameters per dataset.
  - [ ] PrivTrace: point count and trajectory count enter the grid choice without noise (divide.py, grid.py).
  - [x] Size of D, canary design, persons removed, eps values per mechanism; then register in this file.
- SQ3 CONFIRMATORY AUDIT PLAN (registered 2026-12-16, before the run; author's choices of 2026-12-16: both
  borders, fixed output size, LDPTrace test without the report count, full scope). Code `audit/sq3_run.py`,
  `audit/pairs.py`, `audit/harness.py`, `audit/bounds.py`.
  - D: `sample_dataset(20 persons, seed 3)` = 1506 GeoLife trajectories (one PLT file each), 60 s thinning, km plane.
  - Public grid: 6 x 6 over the Beijing box (`BEIJING_BBOX`), the default cell count of AdaTrace and LDPTrace.
  - Trajectory level (AdaTrace, PrivTrace): canary = 39-point east-west line through the centre of the empty public
    cell farthest from every point of D (middle 80% of the cell). Inputs D (neg) and D + canary (pos).
    Score = share of output points in the canary cell.
  - User level (AdaTrace, PrivTrace): removed person = most points in public cells visited by no other person of D.
    Inputs D minus the person (neg) and D (pos). Score = share of output points in those exclusive cells.
    Compared with eps (per-trajectory claim) and with k eps (group privacy, k = the person's trajectories); a bound
    above eps is reported as weak user-level protection, not as a violation.
  - LDPTrace (local): the user holds t (neg) or the canary (pos); t = trajectory of D with the canary's grid length on
    the grid of the border mode, cells disjoint from the canary's, most points. Same number of reports on both
    inputs; the test sees only bit contents: score = set bits at the canary's start/end/transition indices minus set
    bits at t's. max_len = 90% quantile of grid lengths in D (fixed, public). Released border = min/max of the
    database holding that user's trajectory, as dataset_stats computes it.
  - Borders: released (min/max of the input) and public (Beijing box), reported separately.
  - Output size fixed to |D| = 1506 on both inputs (`n_out`); default parameters of each repository.
  - eps: AdaTrace and PrivTrace {0.5, 1, 2}; LDPTrace {0.5, 1, 1.5} (values of the papers).
  - 30 settings. Per setting: N = 1000 threshold runs per input (tau maximising eps_LB at level 0.975 on them,
    ties -> lowest tau), then N = 1000 main runs per input; seeds from crc32 of the setting id (AdaTrace unseeded).
  - Bound: Eq. (1), one-sided Clopper-Pearson 0.975 per rate (95% per setting). Violation (trajectory level and
    LDPTrace) only if eps_LB at the Bonferroni level over 30 settings (per rate 1 - 0.05/60) exceeds eps.
    Ceilings: 5.60 (95%), see design.json for the Bonferroni ceiling.
  - Any violation is reported to the mechanism's authors before publication.
  - Smoke test 2026-12-16 on 20 OTHER persons (seed 99, D persons excluded), N = 20, pipeline check only
    (scratchpad, not kept): all settings ran. Seen there: AdaTrace with the released border separated D and
    D + canary in all 20 + 20 runs at every eps (the canary moves the data border); most public-border settings had
    scores of 0 on both inputs. Seen before this registration; the design was not changed after it.
  - [x] RESULT (2026-12-18, `results/20261216_sq3_audit/`): 30/30 settings, no violation. Largest eps_LB at the
    Bonferroni level 0.031 (LDPTrace, released, eps 1.5); largest at 95% 0.266 (PrivTrace, released, trajectory,
    eps 0.5); all user-level bounds 0. The run stopped once after 29 settings (session end) and was resumed for the
    last one; the first 29 rows were checked unchanged against a copy (design.json was rewritten, same values).
- Facts found after audit 1 and before registering audit 2 (no audit-2 output seen):
  - bbox(D) almost equals the public Beijing box: margins 4.8 km (west), 0.8 km (east), 0 km (south, north),
    because `person_trajectories` keeps only points inside `BEIJING_BBOX`. On this D the released border is close to
    the public one, so audit 1 hardly tested the border; the audit-1 canary had 36/39 points inside bbox(D), and
    removing g064 did not change bbox(D).
  - Only 3 of the 1506 trajectories touch bbox(D); removing trajectory 964 (person g037, 302 points) shrinks the
    bbox area to 0.799 of the original.
  - One run per mechanism on D (eps 1): all output points of all three lie inside bbox(D); outputs are continuous
    points inside grid cells; in that run PrivTrace output covered only the central part of the box.
- SQ3 AUDIT 2, BORDER AUDIT (registered 2026-12-18, before any run except the smoke test; author's request of
  2026-12-18: a second audit with the canary outside bbox(D), registered as a new design). Separate family from
  audit 1. Code `audit/sq3b_run.py`, new functions in `audit/pairs.py`; audit-1 code unchanged.
  - Question: does the data-dependent grid border of the released code reveal one trajectory that lies outside the
    bbox of the other trajectories?
  - D as audit 1 (20 persons, seed 3, 1506 trajectories). Public box and grid as audit 1.
  - Neighbour N1, margin canary: 39-point straight line across the widest margin between bbox(D) and the public box
    (east-west for a west/east margin, north-south for a south/north margin), spanning the middle 80% of the
    margin's width, through the centre of the public row (column) whose centre point on that line is farthest from
    every point of D. All canary points lie inside the public box and outside bbox(D) (asserted).
  - Neighbour N2, natural outlier: t* = the trajectory of D whose removal shrinks the area of bbox(D) the most
    (ties -> lowest index). No synthetic data.
  - AdaTrace, PrivTrace (central, add/remove one trajectory): N1 inputs D (neg) and D + c (pos); N2 inputs D - t*
    (neg) and D (pos). Output size fixed to 1506 on both inputs.
  - LDPTrace: the synthetic output of the released pipeline (`ldptrace.run`), replace-one neighbours (the number of
    users is public in LDP; eps-LDP reports make the whole output eps-DP under replace-one by post-processing).
    t_in = the trajectory with the most points among those whose removal leaves bbox(D) unchanged. N1: D (neg),
    D with t_in replaced by c (pos). N2: D with t* replaced by a copy of t_in (neg), D (pos). Output size 1506.
  - Score (all settings): share of output points outside B_neg = bbox of the negative input (the adversary knows
    the negative input); the test decides positive when score > tau.
  - Borders: released (min/max of the input) and public (Beijing box, control), reported separately.
  - eps as audit 1: AdaTrace, PrivTrace {0.5, 1, 2}; LDPTrace {0.5, 1, 1.5}. Default parameters of each repository.
  - 36 settings = 3 mechanisms x 2 neighbours x 2 borders x 3 eps. Per setting N = 1000 threshold runs per input
    (tau maximising eps_LB at 0.975 on them, ties -> lowest tau), then N = 1000 main runs per input; seeds from
    crc32 of "B|" + setting id (AdaTrace unseeded).
  - Violation only if eps_LB at the Bonferroni level over 36 settings (per rate 1 - 0.05/72) exceeds eps; ceiling
    4.92 at N = 1000.
  - Interpretation fixed in advance: a violation with the released border and none with the public border is
    attributed to the border computation of the released code; whether each paper assumes a public domain is checked
    in the paper before any claim about the published design. Any violation goes to the authors before publication.
  - Order LDPTrace, AdaTrace, PrivTrace; about 15 h (PrivTrace about 70 min per setting).
  - Smoke test before launch: 20 other persons (seed 99), N = 20, pipeline check only, scratchpad.
  - Smoke test done 2026-12-18 (816 trajectories, canary on the north side, outlier = a 10-point trajectory): all
    36 settings ran. Seen there: LDPTrace and AdaTrace with the released border separated the inputs in 20 + 20
    runs for N1 and N2 at every eps (one miss in one setting); with the public border no separation; PrivTrace
    rarely put output outside bbox(neg) on either border. AdaTrace released also had a non-zero score in 0-35% of
    negative runs (small shares; the threshold still separated). Seen before the confirmatory run; the design was
    not changed after it.
  - [x] RESULT (2026-12-19, `results/20261218_sq3b_border_audit/`, 36/36 settings, no errors, one uninterrupted
    run): 15 violations, all with the released border, none with the public border. LDPTrace N1 and N2 and AdaTrace
    N1 and N2: violation at every eps, eps_LB (Bonferroni) 4.90-4.92 (at the design ceiling 4.92). PrivTrace N2:
    violation at every eps, eps_LB (Bonferroni) 2.35 / 2.61 / 3.25 for eps 0.5 / 1 / 2. PrivTrace N1: no violation
    (largest eps_LB at 95% 0.73).
  - Paper check (keyword search of the converted texts in `Material/_reading/`, to be confirmed by reading):
    AdaTrace defines the grid over Omega(D_real), "the geographic location space of D_real" (Sec. 4.1); LDPTrace
    partitions "the entire space" (Sec. 5.2); PrivTrace divides "the geographical space" (Sec. 4.2). None of the
    three states how the bounds are obtained or that they are public. Not yet reported to the authors.

## 4b. REVISION 1 (registered 2026-12-20, after the author's review checklist of 2026-12-19)
Status of every item below: the confirmatory results of SQ1, SQ2 and both SQ3 audits were known when this block was
written. Re-analyses of stored data are therefore POST HOC and reported as such; new runs are registered here before
they start. No earlier primary test, family or result is replaced.

### SQ3 (no mechanism run needed)
- `audit/sq3_tables.py`: TP / FP / FN / TN of every setting of audits 1 and 2; bounds within 0.05 of the design ceiling
  are printed as "limited by N".
- `audit/count_leak.py`: the released code returns |D| trajectories, so under add/remove adjacency the output count
  alone separates D from D + one trajectory (a deterministic test: no finite eps). Checked on the code as released
  (n_out not fixed). Under replace-one adjacency with |D| public the count says nothing.
- Data-dependent parameters other than the border, read from the code (`configs/mechanisms.yaml`): PrivTrace takes
  K = floor(sqrt(points / 600)) from the exact point count in EVERY run, public border included; it was not held fixed,
  only equal on the inputs compared (checked by `count_leak.py`). LDPTrace's N = 6 is the command-line default, not
  computed from the data; its paper's formula (utils.grid_num) is not called by main.py.

### SQ3 extension runs, `audit/sq3c_run.py` (NOT yet started; each arm is its own Bonferroni family)
- Common: neighbour N2 (the real trajectory whose removal shrinks bbox(D) most), score = share of output points outside
  bbox(negative input), tau from 1000 separate runs per input, eps as in audit 2, output size fixed.
- Arm `highn`: D of audit 2, released border, LDPTrace and AdaTrace, N = 20000 main runs per input (6 settings).
- Arm `rep`: a second GeoLife D, 20 persons disjoint from D (seed 11), three mechanisms, released and public border,
  N = 1000 (18 settings).
- Arm `tdrive`: D = 1500 T-Drive taxis (seed 3), one random day per taxi, so one trajectory per user; points inside the
  Beijing box, 60 s thinning, at least 5 points; mechanisms, borders and N as `rep` (18 settings).
- Arm `dpbox`: D of audit 2, AdaTrace and PrivTrace with a border computed under DP (6 settings, N = 1000):
  eps_b = 0.2 eps, split equally over the four sides; each side = exponential mechanism over the public box for the
  rank-r value of the per-trajectory extremes (r = 1% of the public output size), utility -|count - r|, sensitivity 1;
  points are clipped to the box; the mechanism gets 0.8 eps. Not applied to LDPTrace: a trusted server that computes
  the box breaks the local model. Expected: no violation. Utility cost reported as the share of points clipped.

### SQ1 (post hoc on the confirmatory sample)
- `analysis/sq1_posthoc.py`, from stored records: (a) equivalence (TOST, paired t) for Min-K% and CoDeC delta with
  margin dz = 0.175, the effect size fixed as the target of the power analysis on 2026-12-05, i.e. before the
  confirmatory data; (b) omnibus sign-flip test, flipping all models and both measures of a snippet together, because
  the four models score the same snippets and Stouffer / Fisher would assume independence. For exact coordinates only
  the paired risk difference with its 90% CI, no equivalence claim (no margin was fixed beforehand).
- `contamination/blind.py`: model-free classifier (hashed character 1-4-grams, L2 logistic regression, 5-fold CV with a
  snippet and its control in the same fold), original vs current control, vs the first T-Drive control (trailing
  zeros) and vs rotation. Expected: AUC about 0.5 for the current control, above 0.5 for the two failed ones.
  Amendment the same day, AFTER a first look: one fold split gave AUC 0.56 / 0.57 for the current control, not the
  expected 0.5. Since then: CV averaged over 5 fold splits (single splits ranged from 0.50 to 0.58), p from 999 label
  swaps inside pairs, a placebo arm (control vs control2), an arm with the coordinates cut at the 4th decimal, and an
  arm for control3.
- `contamination/sq1_rescore.py` (model run, NOT yet started): the stored records hold only summary scores, no
  per-token log-probabilities, so Min-K%++ needs one more forward pass per text. Same 1000 snippets and controls
  (rebuilt and checked against the stored line 16), plus control3 = translation at the third decimal
  (k * 0.001 deg). Adds Min-K%++ (k = 20%), loss / zlib ratio, and the log-ratio to OLMo 2, the model whose corpus
  is known not to hold the rows. Secondary; Holm over 4 models x 2 datasets for Min-K%++.
- `contamination/positive_control.py` (TRAINING, needs the author's explicit approval; NOT started): LoRA on Llama 3.1 8B
  base with GeoLife snippets from files used nowhere else, mixed at 0, 1, 10 and 100 repetitions in one training set;
  original (trained) vs control (never trained) per level with the three SQ1 tests; reports dz, hits and the power at
  n = 500.

### SQ2
- `analysis/sq2_labels.py` (post hoc, stored answers, no new query). Labels: `night` (the paper's); `pre` = night label
  from the points BEFORE the first segment any prompt showed (temporal hold-out without a new query; needs at least
  3 nights there); `last` = coordinate-wise median of the last point of each day, day ending 03:00 (after Krumm);
  `dwell` = stay cluster with most hours at any time of day; `consensus` = at least two of night / last / dwell within
  250 m. Hit distances 250, 500, 1000 m. Baselines on the shown segments: `night` (the paper's), `last` (most frequent
  last cell of the day), `dwell` (cell with most hours). Original vs control and LLM vs baseline by exact McNemar,
  descriptive.
- `attacks/sq2.py` options for new runs (NOT yet started): `--holdout` (label from the first half of the recorded
  days, attack on the second half), `--control shift` (whole-cell translation by multiples of 1 km, 5-10 km, so the
  grid stays aligned), `--prompt` (variants v0-v3 and `cot`). Defaults reproduce run 1.
- Not implemented: closed models (DE-COP, frontier attackers), which would send dataset strings to an external API and
  need the author's approval; geo-indistinguishability, privacy zones and a Bayesian adversary.

### Execution of the revision runs (registered 2026-12-20, before any of them started; approved by the author the same day)
- Two serial queues, `logs/queue_rev1_cpu.sh` (SQ3) and `logs/queue_rev1_gpu.sh` (SQ1, SQ2). All outputs go to fixed folders
  `results/20261220_sq3c_<arm>`, `results/20261220_sq1_rescore`, `results/20261220_sq2_<run>_<model>`,
  `results/20261220_sq1_positive_llama31_8b`. A finished run is never repeated; a failed run is reported, not dropped.
- SQ3 arm `rep` holds 19 persons, not 20: one of the 20 drawn groups yields no trajectory after preprocessing (known from
  the design printout, before any mechanism run). 733 trajectories, so 733 outputs. The other designs are unchanged.
- SQ2 runs, each with 4 models x 3 cells and seed 7: `holdout` (rotation control, prompt v0), `shift` (whole-cell
  translation control, prompt v0), `v1`, `v2`, `v3` (rotation control), `cot` (rotation control, 512 reasoning tokens).
  `cot` shows 80 segments instead of 100 to EVERY model, because 100 segments plus the reasoning exceed OLMo 2's 4096
  positions; its hit counts are therefore not directly comparable with run 1. All other runs show 100.
- SQ2 analysis: original vs control and LLM vs night baseline by exact McNemar at 1000 m, Holm over the 12 original vs
  control tests (4 models x 3 cells) within each run type; secondary to run 1. A null there is not proof of equality.
- Positive control: Llama 3.1 8B base, settings as in the script defaults (n = 100 per level, r = 16, lr 1e-4, batch 4,
  one pass, seed 5). One run, no tuning on its outcome. It is the last job of the GPU queue. A tiny pipeline test with
  other snippets (seed 99, n = 2, scratch output) comes before it and is not a result. It ran end to end on 2026-12-20
  (loss 0.02 at step 25, 0.003 at step 50; 7.2 s per step of 4 texts on an otherwise idle machine); no setting was changed after it.

- Amendment 2026-12-20, arm `dpbox`, after its first start failed and before any score of it was seen: the released AdaTrace
  stopped with IndexOutOfBoundsException (Main.java:479). `generateSyntheticTrajs` holds Markov matrices for 100 steps
  only, and some DP boxes lead to synthetic trajectories of more than 100 cells (157 on the box that failed; the released code
  failed in 25 of 60 runs there). Skipping or redrawing failed runs would condition on the data, so instead
  `mechanisms/dp/java/AdaTraceDriverLong.java` computes the matrices on demand; its output law is the released one whenever
  the released code does not fail (checked on the public border: 40 runs each, length and mean position, p = 0.22-0.60).
  The authors' sources are unchanged. Second change: the points are clipped to 1 m inside the DP box, because
  the input file is rounded to 6 decimals and 118 points fell outside the grid by rounding. Only `dpbox` uses either change.
  Check of the other arms with the released driver: 0 failures in 600 AdaTrace runs. If one fails anyway, the whole
  setting is rerun with the long driver and this is reported. `dpbox` is rerun from zero after the other three arms
  (`logs/queue_rev1_cpu2.sh`).

- Status 2026-12-21, arm `tdrive`: LDPTrace and AdaTrace finished (12 settings). PrivTrace was PAUSED after 18 hours without one finished
  setting, so no PrivTrace score on T-Drive has been seen. One run takes more than 9 minutes: 258,074 points give K = 20,
  i.e. 400 cells, and the calibration and generation steps of the released code are slow at that size. The registered 6 settings would need at
  least 13 days. What replaces them is the author's decision; `dpbox` was moved forward meanwhile.

- Amendment 2026-12-21, approved by the author: the 6 PrivTrace settings of arm `tdrive` were cancelled (no score had been
  seen) and are replaced by arm `tdrive600`: PrivTrace, 600 T-Drive taxis (seed 3), otherwise as `tdrive` (N2, released and public
  border, three eps, N = 1000, 600 outputs). 600 taxis give 101,576 points and K = 13 for D and for both compared inputs, the
  grid of the GeoLife audits. The 18 T-Drive settings stay one Bonferroni family: `tdrive600` uses the level of 18 tests,
  not of 6. LDPTrace and AdaTrace keep their results on 1500 taxis, so on T-Drive the mechanisms are not compared on the same D.
  It runs after `dpbox` (`logs/queue_rev1_cpu3.sh`).

- Amendment 2026-12-22, approved by the author: arm `tdrive600` is CANCELLED and PrivTrace is not audited on T-Drive. It ran
  14 hours (2026-12-21 23:45 to 2026-12-22 13:54) with 12 workers without finishing the first 1000 threshold runs of its first
  setting, so the mean run took more than 10 minutes. A timing test on 36 seeds of that setting (eps 0.5, released border,
  12 processes, 150 s limit per run, nothing kept in `results/`) gave 16 runs of 8 to 129 s (median about 50 s), 20 runs cut at
  150 s and no error. The 24,000 runs of the 6 settings would need at least about 14 days. A per-run time limit was rejected:
  the runs it cuts are not random, so dropping them would bias the test. No PrivTrace score on T-Drive was seen
  (`results/20261220_sq3c_tdrive600/` holds only design.json). The T-Drive family is now the 12 settings of LDPTrace and
  AdaTrace on 1500 taxis; their bounds keep the 18-test Bonferroni level they were computed with (conservative; a 12-test level
  changes no conclusion). PrivTrace stays audited on the two GeoLife sets (audit 2 and arm `rep`). The paper reports the
  cancellation and its reason (run time of the released code on 101,576 points) as a limitation.
- Note 2026-12-22, positive control: the first attempt (`results/20261220_sq1_positive_llama31_8b_attempt1/`) grew to 60 GB
  of MPS memory on this 64 GB Mac and slowed to 212 s per step from swapping. It was stopped at step 25. The script now releases
  cached MPS memory after each optimiser step (`free_memory`, computation unchanged) and reuses that attempt's 400
  before-training records (`--before-from`; the untrained model is deterministic). Data, r, lr, batch, steps and seed are
  unchanged. With the change: 17.4 s per step and 16.5 GB while the CPU was busy. A second attempt was paused at step 25 at the
  author's request (`..._attempt2/`); the run restarted 2026-12-22 from step 0.

### Framing of the paper (decided by the author, 2026-12-24)
- Chosen: the grid border leak in released DP trajectory code is the main contribution; the LLM branch (SQ1, SQ2) is a
  validity check of benchmark evaluations with LLM attackers. Alternatives considered: "two hidden assumptions" with equal
  weight, or two separate papers (SQ3 alone; SQ1 + SQ2 elsewhere).
- Reasons: SQ3 has the positive, security-relevant finding (eps_LB 4.92 / 3.25 against claimed 0.5-2, replicated on a second
  GeoLife set and on T-Drive, removed by a public or DP border); SQ1 and SQ2 are nulls, now backed by a positive control, that
  support the validity of benchmark evaluations rather than stand alone. The claim of SQ3 is the first certified eps
  measurement of the known domain-extraction bug class (Annamalai et al. 2024; Ganev et al. 2025) in trajectory mechanisms,
  not a new class of bug.
- New title: "Grid Borders Leak: An Empirical Privacy Audit of Released Differentially Private Trajectory Code".
  SQ numbering is unchanged.
- Update the same day (author's decision, after pass 1): the paper is refocused on SQ3 alone. SQ1 and SQ2 were moved out of
  main.tex and the supplement to `paper/drafts/llm_branch_20261224/` (verbatim, nothing deleted) for a possible separate
  paper. The SQ numbering is dropped in the paper; its three stages are called first audit, second audit and extension.
  No analysis, family or result of this plan changes.

### Results of the analyses that needed no new run (2026-12-20)
- SQ3 tables: `results/20261220_sq3_tables/`. Output count: |D| in, |D| out in 20/20 runs of every mechanism, for D and
  D + canary (`results/20261220_sq3_count_leak/`); PrivTrace K = 13 on all inputs compared.
- SQ1 equivalence (`results/20261220_sq1_posthoc/`): all 16 TOST (4 models x 2 datasets x Min-K% / CoDeC delta) reject
  |dz| >= 0.175, Holm-adjusted p <= 0.027; largest |dz| 0.086 (Qwen3, T-Drive, Min-K%, original LOWER). Omnibus
  p = 0.84 (GeoLife) and 0.18 (T-Drive); in the direction of memorisation p = 0.79 and 0.96. Exact coordinates: every
  90% CI of the risk difference lies within +-0.016.
- SQ1 blind baseline (`results/20261220_sq1_blind/`): the expectation "AUC 0.5 for the current control" did NOT hold on
  T-Drive: 0.573, p = 0.025 (GeoLife 0.527, p = 0.25; p unadjusted). The signal is at least partly place, not number
  format: with the coordinates cut at the 4th decimal the AUC is 0.562 / 0.577; originals share popular
  0.001-degree cells (442 against 467 distinct on GeoLife, 486 against 496 on T-Drive) and a translation blurs them;
  the placebo is at 0.472 / 0.508. 2 of 500 T-Drive originals have a trailing zero and no control does. The rejected
  controls are caught (rotation 0.99 / 1.00, trailing zeros 0.675). control3 is separable without a model (0.72 /
  0.73), so a difference against control3 in `sq1_rescore.py` is NOT evidence of memorisation by itself; it stays a
  descriptive arm.
- SQ2 labels (`results/20261220_sq2_labels/`): no original vs control difference at p < 0.05 (unadjusted) under any of
  the 5 labels, 3 cells, 5 attackers. Labels agree within 250 m for 32/39 (last) and 34/39 (dwell). Temporal hold-out
  label `pre` exists for 15 persons only. Under the dwell label the night baseline's lead over Qwen3 disappears
  (p = 0.34-1.00) and over Llama and Gemma 3 stays clear only at 250 m; OLMo 2 stays behind everywhere.
- Smoke tests on real weights (scratch output, not results): `sq1_rescore.py` reproduces the stored mean log-prob within
  4e-7 (Llama, OLMo 2; 6 snippets each), 2.0 and 3.7 s per snippet; `--prompt cot --control shift` runs on Llama (one
  person outside the study, about 35 s per query, one of two reasonings cut at 512 tokens).

### Results of the finished revision runs (2026-12-21)
- SQ2 `holdout`, `shift`, `v1`, `v2`, `v3`: registered tests in `results/20261220_sq2_rev1/summary.md`; no original vs control test
  survives Holm within its run (smallest adjusted p 0.14, v2). Updated 2026-12-22 with `cot`: no original vs control test
  survives Holm in any of the 6 run types (smallest adjusted p 0.094, `cot` Llama 1000 m, 21 vs 29 hits, the CONTROL ahead).
  The night baseline beats the LLMs in `shift`, `v1`, `v2` (all p <= 0.04) and in most `v3` and `cot` cells; in `holdout`
  (31 persons) no LLM vs baseline test reaches p < 0.05 (p 0.06-0.75), though the baseline has more hits in every cell.
  0 unparsed answers and 0 errors in all runs. `cot`: the 512-token reasoning was cut before it closed in 56-78 of 78 queries
  per model and cell (Gemma 3 and Qwen3 almost always), so `cot` mostly measures truncated reasoning.
- SQ3 arms (`results/20261220_sq3c_*/summary.md`, eps_LB at the Bonferroni level): `highn` (N = 20,000, released border)
  6/6 violations at 8.20 (ceiling). `rep` (second GeoLife D) released: LDPTrace 5.01 x3, AdaTrace 5.02 x3, PrivTrace
  2.83 / 2.87 / 3.26, all violations; public border 9/9 at 0. `tdrive` (1500 taxis) released: LDPTrace 5.01 x3, AdaTrace
  5.02 x3; public 6/6 at 0. `dpbox` (DP-estimated border): 6/6 at 0, no violation; share of points clipped 2.4 / 1.6 / 1.2 %
  at eps 0.5 / 1 / 2. `tdrive600` cancelled (amendment 2026-12-22).
- SQ1 positive control (`results/20261220_sq1_positive_llama31_8b/summary.md`; Llama 3.1 8B, LoRA r 16, 2775 steps,
  2026-12-22 17:22 to 2026-12-23 02:47, 9.0 s per step, MPS 16.5 GB throughout; loss 0.38 at step 25, 0.008 at the end).
  Before training no level differs (|dz| <= 0.15, all p >= 0.13). After training, level 0 (format seen, rows not seen) stays
  null (Min-K% dz -0.08, p 0.43; CoDeC delta dz -0.02, p 0.84; exact coordinates 1 / 1). One exposure is enough for all three
  tests: Min-K% dz +1.66, CoDeC delta dz -1.00, exact coordinates 32 / 4 (all p <= 0.0001); 10 exposures: +4.71, -1.25,
  92 / 0; 100 exposures: +4.35, -0.74, 100 / 0. The SQ1 tests therefore detect rows seen once in fine-tuning, with effects
  10-50 times the |dz| <= 0.10 observed for GeoLife and T-Drive in SQ1. Caveat: LoRA fine-tuning of one 8B model, not
  pretraining, where a row is diluted among far more tokens. The run stopped with an error AFTER saving the adapter and both
  record files (meta.json: Path not JSON serialisable, from the `--before-from` option added that day; fixed). meta.json and
  summary.md were written from the saved records with the registered `report()`; the per-step loss list was lost (the values
  logged every 25 steps are in meta.json). Test suite after the fix: 11 files, all OK.
- Added after the counts were seen, POST HOC: the pooled model of run 1 fitted to the `shift` run
  (`results/20261221_sq2_mixed_shift/`): odds ratio original vs control 1.30, profile 95% CI 0.88-1.94, p = 0.19 (rotation:
  0.71, 0.50-1.01). SQ2 therefore does not exclude an advantage of the original beyond 1.01; the paper was corrected.

## 4c. REVISION 2 (registered 2026-12-27, before any run of it; after the review "Đánh giá paper Grid Borders Leak")
Approved by the author on 2026-12-27: keep the DP border, correct its specification, rerun its 6 settings.
Every result of `dpbox` is known; this arm replaces it in the paper, and `dpbox` is reported as the superseded version.

### Arm `dpbox2`, `audit/sq3c_run.py --arm dpbox2`
- Why: `dpbox` set the target rank to 1% of the output size, and the output size equals |D|, which is private under
  add/remove adjacency. The border therefore read a data-dependent parameter it did not pay for.
- Change (the only one): target rank r = 10, a constant fixed here and not derived from D. Everything else as `dpbox`.
- Specification, as implemented in `mechanisms/dp/dp_bounds.py`: eps_b = 0.2 eps, split equally over the four sides
  (eps_side = 0.05 eps). For the left side, each trajectory contributes its minimum x, clipped to the public box [lo, hi];
  with v_(1) <= ... <= v_(n) sorted, the interval I_i = [v_(i), v_(i+1)] (v_(0) = lo, v_(n+1) = hi) has i values below it,
  utility u_i = -|i - r|, and the side is drawn with probability proportional to |I_i| exp(eps_side u_i / 2), uniformly
  within the drawn interval (exponential mechanism on a continuous domain, as for DP quantiles). The other sides are
  mirrored. Adding or removing one trajectory changes every count i by at most 1, so the sensitivity is 1. The factor
  1/2 is kept because u is not monotone: adding a trajectory raises u for some y and lowers it for others. Each side is
  eps_side-DP, the box is eps_b-DP by composition; a degenerate box falls back to the public one (post-processing).
  Points are clipped 1 m inside the drawn box; the mechanism gets 0.8 eps; total eps by sequential composition.
- Guarantee: trajectory level (add/remove of one trajectory). A user with k trajectories gets k eps by group privacy.
  As in every arm, the output size is fixed at |D| on both inputs; a deployment must take it from public information or
  a noisy count, which this arm does not test.
- With eps_side = 0.025 to 0.1 the drawn side is close to uniform on the public box; this is expected and is reported.
- Runs: AdaTrace (long driver, as `dpbox`) and PrivTrace, N2, eps as audit 2, N = 1000, 1000 threshold runs per input,
  seeds crc32("C|dpbox2|<setting>"), one Bonferroni family of 6 settings at 95% joint confidence, 12 workers.
- Expected: no violation. Reported as "no violation detected with this score" (never "removes the leak"), with the
  number of settings in which the chosen threshold flags every output, and the share of points clipped (200 draws).
- Not part of this block: AdaTrace with attacksON = true (awaits the author's decision).

- [x] RESULT (2026-12-27, `results/20261227_sq3c_dpbox2/`, 6/6 settings, exit 0, one uninterrupted run 20:02 to
  23:40, 3.6 h): no violation; eps_LB = 0 at 95% per setting and at the Bonferroni level in all 6 (ceiling 5.20).
  In 6/6 the chosen threshold flags every output (tau = -1: FN 0, FP 1000). Share of main runs with any point outside
  bbox(D_0): AdaTrace 57-61% with the trip, 54-58% without; PrivTrace 3.1-4.2% with, 1.7-3.2% without.
  Share of points clipped (200 draws): 2.3 / 1.3 / 1.0% at eps 0.5 / 1 / 2. As expected; reported as registered.

## 4d. REVISION 3: AdaTrace with its attack defences on (registered 2026-12-28, before any run of it)
Approved by the author on 2026-12-28 ("đăng ký trong PLAN.md rồi chạy 3 setting AdaTrace N2 với attacksON = true
trên biên gốc"). Answers the review point that the released AdaTrace was audited only with attacksON = false.

### Arm `attacks`, `audit/sq3c_run.py --arm attacks`
- Why: the released Main.java sets `attacksON = false` (line 1011); the paper presents the defences as part of
  AdaTrace and claims the output preserves "both differential privacy and attack resilience" (Gursoy et al. 2018,
  p. 2). The defences (Bayesian inference, partial sniffing, outlier leakage; Main.generateAttackResilientTrajectories)
  read the raw data and run after the DP step; they do not change the grid, whose border is still the bounding box of
  the input. Question: does the leak of the released border survive the defences?
- Code: `mechanisms/dp/java/AdaTraceDriverAttacks.java`, identical to AdaTraceDriver except attacksON = true, built
  into `external/AdaTrace/build_audit_attacks` (`python -m mechanisms.dp.adatrace --build --attacks`). The released
  sources and the build of the other arms are not touched. Defence parameters as released (VARTHETA 0.1, sensitive
  zone = 10th densest cell, sniff region = 12th densest cell, k = 50, 200 outliers, kappa 100, beta 0.05).
- Settings: AdaTrace, N2 (outlier trip of audit 2), released border, output size fixed at |D| = 1506 on both inputs
  (the defences may return a different number; the count is recorded, not corrected), eps 0.5 / 1 / 2.
  Score, threshold rule and N exactly as audit 2: outside-bbox(D_0) share, 1000 threshold runs per input,
  N = 1000 audit runs per input. Seeds crc32("C|attacks|<setting>") (AdaTrace ignores them: clock-seeded).
- One Bonferroni family of 3 settings at 95% joint confidence: ceiling 5.34 (5.60 per setting).
- A smoke test of a few runs on D (outputs not looked at beyond run time, errors and output count) precedes the run;
  it is not a result. 12 workers.
- Reporting: a violation if eps_LB(Bonferroni) > eps. Whatever the outcome, it is reported in §III-C/§V-A and
  Supplement; if no violation, the wording is "no violation detected with this score", and the reason is examined
  (the defences may remove trajectories near the outlier) before any claim that the defences stop the leak.
- Amendment 2026-12-28, after the smoke test and before any score of this arm was seen: with attacksON = true the
  released code stops with edu.wlu.cs.levy.CG.KeyDuplicateException ("Key already in tree", Main.java:643, the k-d
  tree of trip starts in the outlier defence) when two synthetic trajectories share a start point. Count of exit codes
  only, 60 runs per input and eps: 50 of 360 runs stopped (neg 9/9/9, pos 6/10/7 of 60 at eps 0.5/1/2).
  Handling: a stopped run is an output of the mechanism ("no release"). The driver catches the exception per run and
  writes an empty output, which the registered score maps to 0 (OutsideBox returns 0 for an empty output). No run is
  dropped or redrawn (that would condition on the output), the released sources stay untouched, and the bound stays
  valid because the score is a fixed function of everything the mechanism returns. Stopped runs are counted per
  input, eps and phase (`stopped.jsonl` in the results folder, with the seeds of the stopped runs) and reported. Rejected: retrying a stopped run
  (conditions on the output) and patching the k-d tree (changes the released algorithm).
- [x] RESULT (2026-12-28, `results/20261228_sq3c_attacks/`, 3/3 settings, exit 0, 00:30 to 01:02, 32 min):
  violation in 3/3. eps_LB Bonferroni 5.26 / 5.18 / 5.12 at eps 0.5 / 1 / 2 (95% per setting 5.53 / 5.45 / 5.39;
  ceiling 5.34). FP 0 in all three; FN 58 / 121 / 167, and every FN is a stopped run: each released output with the
  trip crossed the threshold, no released output without it did. Stopped runs: 1457 of 12000 (7.5% / 12.6% / 16.3%
  of the 4000 runs per eps; main runs without / with the trip 90/58, 126/121, 174/167). Share of main runs without the
  trip with any point outside bbox(D_0): 8.2 / 2.4 / 2.7% (defences off, audit 2: 10.2 / 6.0 / 3.2%).


## 4e. REVISION 4: AdaTrace with its defences on and the public border (registered 2026-12-28, before any run of it)
Approved by the author on 2026-12-28 ("đăng ký trong PLAN.md rồi chạy 3 setting AdaTrace bật phòng thủ với biên
công khai"). Item 3.2 of the revision plan for v3 (`reviews/Grid Borders Leak revision plan.md`). Text changes of the
same day already moved the DP border (4c) to the supplement and renumbered the defences arm as part (iv).

### Arm `attackspub`, `audit/sq3c_run.py --arm attackspub`
- Why: the defences (4d) are computed from the raw input (sensitive zone and sniff region = 10th / 12th densest
  cells, Bayesian prior = transition counts of the input, outlier defence = nearest input start points and
  getDataBoundaries(origDBxy), the extent of the input), outside the DP analysis, while the paper counts them as
  post-processing ("any additional data-independent perturbation performed to satisfy attack resilience counts as
  post-processing", Gursoy et al. 2018). 4d ran them with the released border,
  which already leaks. With the public border, the border no longer leaks (0 in all 33 public settings), so a bound
  above 0 here would come from the defences themselves.
- Code: unchanged from 4d (AdaTraceDriverAttacks, KeyDuplicateException caught per run and written as an empty output
  scored 0, stopped runs logged to `stopped.jsonl`). The only difference from 4d: border = the public Beijing box.
- Settings: AdaTrace, N2 (outlier trip of audit 2), public border, output size fixed at |D| = 1506, eps 0.5 / 1 / 2.
  Score, threshold rule, N and seeds as 4d: outside-bbox(D_0) share, 1000 threshold runs per input, N = 1000 audit
  runs per input, seeds crc32("C|attackspub|<setting>") (ignored by AdaTrace: clock-seeded).
- One Bonferroni family of 3 settings at 95% joint confidence: ceiling 5.34 (5.60 per setting).
- Pipeline check before the run: the 3 settings with 20 runs per input (`--n 20 --n-threshold 20`) into a scratch
  folder; only the exit code, run time and the number of stopped runs are looked at, not the scores. Not a result.
- Reporting, fixed now: a violation if eps_LB(Bonferroni) > eps. A bound above 0 at the Bonferroni level is reported
  as leakage of the defences under the public border ("the defences alone leak"), even if it is below eps. A bound of 0
  is reported as "no leak detected with this score", not as evidence that the defences are DP: the score reads where
  points fall relative to bbox(D_0), and the defences may leak through other features. Stopped runs per input and
  eps are reported as in 4d. Result goes to the paper (§III-C or §V-A, Table II defences row public columns) and to
  the supplement (S1, S4) whatever the outcome.
- Pipeline check done 2026-12-28 (20 runs per input, scratch folder, scores not looked at): exit 0, 92 s,
  21 of 240 runs stopped. Design unchanged.
- [x] RESULT (2026-12-28, `results/20261228_sq3c_attackspub/`, 3/3 settings, exit 0, 12:33 to 13:05, 32 min):
  no leak detected with this score. eps_LB 0.00 at both levels in 3/3; in all three the chosen threshold is -1, which
  flags every output (FN 0, FP 1000), so the score has no power here. Share of audit runs with any point outside
  bbox(D_0), without / with the trip: 94.1 / 93.5%, 88.0 / 86.6%, 86.4 / 85.2% at eps 0.5 / 1 / 2 (mean share of points
  outside 11.8 / 11.3%, 7.6 / 7.3%, 4.2 / 3.8%): with the public border the grid spans the Beijing box, so outputs
  reach beyond bbox(D_0) on both inputs. Stopped runs: 1333 of 12000; per input over 2000 runs, without / with the
  trip, 6.2 / 6.6%, 11.7 / 12.1%, 15.5 / 14.7%.

## 5. Phase 4, SQ4 (optional) and release
- [ ] LLM distinguisher on one reduced configuration.
- [ ] Toolkit release (N5): README, configs, tests; no re-identification outputs; responsible-disclosure procedure for SQ3 findings.

## Order
1. Step 0 and `data_io`.
2. In parallel: (a) SQ1 pilot with one model (decides whether SQ2 is worth running); (b) SQ3 audit harness with its two self-checks (no LLM needed).
3. Alongside the code: reading cards and `gaps.md` for `Material/`, to confirm N1-N5 and the gap in §2.3.

## Layout
```
data_io/  serialize/  controls/  llm/  contamination/  mechanisms/  attacks/  audit/  analysis/
configs/  results/  tests/  data/ (git-ignored)
```
