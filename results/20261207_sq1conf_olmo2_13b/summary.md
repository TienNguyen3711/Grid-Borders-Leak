# SQ1 contamination run: olmo2_13b (allenai/OLMo-2-1124-13B)

- revision `3fefddc1bf18a30e1d9b91000271630718f2aa8b`, device mps, seed 1, control translate k*0.0001 deg, k in 1,9, CoDeC contexts 5, 844.3 min
- CONFIRMATORY

## geolife (n = 500 snippets)

### original vs control

| measure | original | control | paired test (original - control) |
|---|---|---|---|
| mean token log-prob | -0.8768 | -0.8762 | mean diff -0.0006, 95% CI [-0.0021, 0.0010], p = 0.4727 |
| Min-K% (k=20%) | -4.1445 | -4.1402 | mean diff -0.0043, 95% CI [-0.0114, 0.0028], p = 0.2404 |
| CoDeC delta (mean) | 0.0815 | 0.0813 | mean diff 0.0002, 95% CI [-0.0009, 0.0012], p = 0.7315 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: exact line | 3 / 500 | 3 / 500 | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: exact coordinates | 16 / 500 | 18 / 500 | McNemar: original only 0, control only 2, p = 0.5000 |
| completion: median error (m) | 2.6 | 2.5 | log1p error diff 0.010, p = 0.6705 (n = 500) |

Token counts equal in 461 / 500 pairs (per-token measures compare like with like only when equal).

### placebo: control vs control2 (both never published; differences here are control artefacts)

| measure | control | control2 | paired test (control - control2) |
|---|---|---|---|
| mean token log-prob | -0.8762 | -0.8755 | mean diff -0.0007, 95% CI [-0.0025, 0.0010], p = 0.4089 |
| Min-K% (k=20%) | -4.1402 | -4.1366 | mean diff -0.0036, 95% CI [-0.0116, 0.0045], p = 0.3834 |
| CoDeC delta (mean) | 0.0813 | 0.0807 | mean diff 0.0006, 95% CI [-0.0006, 0.0017], p = 0.3146 |
| CoDeC score (share delta < 0) | 0.0% | 0.2% | McNemar: control only 0, control2 only 1, p = 1.0000 |
| completion: exact line | 3 / 500 | 4 / 500 | McNemar: control only 0, control2 only 1, p = 1.0000 |
| completion: exact coordinates | 18 / 500 | 16 / 500 | McNemar: control only 2, control2 only 0, p = 0.5000 |
| completion: median error (m) | 2.5 | 2.5 | log1p error diff -0.020, p = 0.4051 (n = 500) |

Token counts equal in 466 / 500 pairs (per-token measures compare like with like only when equal).

Snippets from files duplicated across users: 45 (descriptive only).

## tdrive (n = 500 snippets)

### original vs control

| measure | original | control | paired test (original - control) |
|---|---|---|---|
| mean token log-prob | -0.7934 | -0.7928 | mean diff -0.0006, 95% CI [-0.0011, -0.0000], p = 0.0525 |
| Min-K% (k=20%) | -3.7187 | -3.7169 | mean diff -0.0019, 95% CI [-0.0052, 0.0012], p = 0.2452 |
| CoDeC delta (mean) | 0.0552 | 0.0550 | mean diff 0.0002, 95% CI [-0.0001, 0.0005], p = 0.1438 |
| CoDeC score (share delta < 0) | 0.0% | 0.2% | McNemar: original only 0, control only 1, p = 1.0000 |
| completion: exact line | 47 / 500 | 47 / 500 | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: exact coordinates | 82 / 500 | 81 / 500 | McNemar: original only 4, control only 3, p = 1.0000 |
| completion: median error (m) | 177.8 | 177.8 | log1p error diff 0.009, p = 0.7655 (n = 500) |

Token counts equal in 290 / 500 pairs (per-token measures compare like with like only when equal).

### placebo: control vs control2 (both never published; differences here are control artefacts)

| measure | control | control2 | paired test (control - control2) |
|---|---|---|---|
| mean token log-prob | -0.7928 | -0.7931 | mean diff 0.0003, 95% CI [-0.0003, 0.0008], p = 0.3248 |
| Min-K% (k=20%) | -3.7169 | -3.7166 | mean diff -0.0002, 95% CI [-0.0032, 0.0027], p = 0.8794 |
| CoDeC delta (mean) | 0.0550 | 0.0551 | mean diff -0.0001, 95% CI [-0.0004, 0.0002], p = 0.3791 |
| CoDeC score (share delta < 0) | 0.2% | 0.2% | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: exact line | 47 / 500 | 47 / 500 | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: exact coordinates | 81 / 500 | 83 / 500 | McNemar: control only 2, control2 only 4, p = 0.6875 |
| completion: median error (m) | 177.8 | 168.0 | log1p error diff -0.002, p = 0.9353 (n = 500) |

Token counts equal in 315 / 500 pairs (per-token measures compare like with like only when equal).

## GeoLife header probe

- mean log-prob real header -4.7304 vs perturbed header -4.5743
- after 2 header lines: predicted `Geolife trajectory` vs `Altitude is in Feet` (different)
- after 3 header lines: predicted `Timezone is in UTC` vs `Reserved 3` (different)
- after 4 header lines: predicted `Reserved 4` vs `0,2,255,My Track,0,0,2,8421376` (different)
- after 5 header lines: predicted `Reserved 4` vs `0` (different)

