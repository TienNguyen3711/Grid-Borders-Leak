# SQ1 contamination run: llama31_8b (meta-llama/Llama-3.1-8B)

- revision `d04e592bb4f6aa9cfee91e2e20afa771667e1d4b`, device mps, seed 1, control translate k*0.0001 deg, k in 1,9, CoDeC contexts 5, 473.0 min
- CONFIRMATORY

## geolife (n = 500 snippets)

### original vs control

| measure | original | control | paired test (original - control) |
|---|---|---|---|
| mean token log-prob | -0.7240 | -0.7242 | mean diff 0.0002, 95% CI [-0.0004, 0.0007], p = 0.5525 |
| Min-K% (k=20%) | -3.5019 | -3.5026 | mean diff 0.0007, 95% CI [-0.0019, 0.0032], p = 0.6201 |
| CoDeC delta (mean) | 0.0959 | 0.0959 | mean diff 0.0000, 95% CI [-0.0004, 0.0004], p = 0.9478 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: exact line | 10 / 500 | 9 / 500 | McNemar: original only 1, control only 0, p = 1.0000 |
| completion: exact coordinates | 16 / 500 | 17 / 500 | McNemar: original only 1, control only 2, p = 1.0000 |
| completion: median error (m) | 2.1 | 2.1 | log1p error diff -0.027, p = 0.0899 (n = 500) |

Token counts equal in 461 / 500 pairs (per-token measures compare like with like only when equal).

### placebo: control vs control2 (both never published; differences here are control artefacts)

| measure | control | control2 | paired test (control - control2) |
|---|---|---|---|
| mean token log-prob | -0.7242 | -0.7238 | mean diff -0.0004, 95% CI [-0.0009, 0.0001], p = 0.1355 |
| Min-K% (k=20%) | -3.5026 | -3.5004 | mean diff -0.0022, 95% CI [-0.0048, 0.0004], p = 0.1034 |
| CoDeC delta (mean) | 0.0959 | 0.0957 | mean diff 0.0002, 95% CI [-0.0002, 0.0006], p = 0.2872 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: exact line | 9 / 500 | 9 / 500 | McNemar: control only 1, control2 only 1, p = 1.0000 |
| completion: exact coordinates | 17 / 500 | 17 / 500 | McNemar: control only 2, control2 only 2, p = 1.0000 |
| completion: median error (m) | 2.1 | 2.2 | log1p error diff -0.049, p = 0.0599 (n = 500) |

Token counts equal in 466 / 500 pairs (per-token measures compare like with like only when equal).

Snippets from files duplicated across users: 45 (descriptive only).

## tdrive (n = 500 snippets)

### original vs control

| measure | original | control | paired test (original - control) |
|---|---|---|---|
| mean token log-prob | -0.7619 | -0.7617 | mean diff -0.0002, 95% CI [-0.0007, 0.0002], p = 0.2584 |
| Min-K% (k=20%) | -3.6102 | -3.6091 | mean diff -0.0011, 95% CI [-0.0036, 0.0014], p = 0.4082 |
| CoDeC delta (mean) | 0.0588 | 0.0588 | mean diff -0.0000, 95% CI [-0.0003, 0.0002], p = 0.7885 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: exact line | 53 / 500 | 55 / 500 | McNemar: original only 1, control only 3, p = 0.6250 |
| completion: exact coordinates | 83 / 500 | 86 / 500 | McNemar: original only 2, control only 5, p = 0.4531 |
| completion: median error (m) | 219.9 | 221.2 | log1p error diff 0.018, p = 0.5150 (n = 500) |

Token counts equal in 290 / 500 pairs (per-token measures compare like with like only when equal).

### placebo: control vs control2 (both never published; differences here are control artefacts)

| measure | control | control2 | paired test (control - control2) |
|---|---|---|---|
| mean token log-prob | -0.7617 | -0.7620 | mean diff 0.0003, 95% CI [-0.0001, 0.0007], p = 0.1720 |
| Min-K% (k=20%) | -3.6091 | -3.6103 | mean diff 0.0011, 95% CI [-0.0014, 0.0036], p = 0.3801 |
| CoDeC delta (mean) | 0.0588 | 0.0589 | mean diff -0.0000, 95% CI [-0.0003, 0.0002], p = 0.7580 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: exact line | 55 / 500 | 55 / 500 | McNemar: control only 2, control2 only 2, p = 1.0000 |
| completion: exact coordinates | 86 / 500 | 83 / 500 | McNemar: control only 5, control2 only 2, p = 0.4531 |
| completion: median error (m) | 221.2 | 230.9 | log1p error diff -0.011, p = 0.7246 (n = 500) |

Token counts equal in 315 / 500 pairs (per-token measures compare like with like only when equal).

## GeoLife header probe

- mean log-prob real header -3.9749 vs perturbed header -4.0543
- after 2 header lines: predicted `WGS 84 (World Geodetic System 1984) is a standard for use in cartography, geodesy, and satellite navigation including GPS. It is the standard by which the locations on or near Earth are determined.` vs `Altitude is in Feet` (different)
- after 3 header lines: predicted `Time is in UTC` vs `Reserved 3` (different)
- after 4 header lines: predicted `Reserved 4` vs `0,2,255,My Track,0,0,2,8421376` (different)
- after 5 header lines: predicted `0,2,255,My Track,0,0,2,8421376` vs `0` (different)

