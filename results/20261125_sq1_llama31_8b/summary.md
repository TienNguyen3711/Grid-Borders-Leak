# SQ1 contamination run: llama31_8b (meta-llama/Llama-3.1-8B)

- revision `d04e592bb4f6aa9cfee91e2e20afa771667e1d4b`, device mps, seed 0, control translate k*0.0001 deg, k in 1,9, CoDeC contexts 2, 68.7 min
- PILOT (exploratory)

## geolife (n = 100 snippets)

### original vs control

| measure | original | control | paired test (original - control) |
|---|---|---|---|
| mean token log-prob | -0.7604 | -0.7620 | mean diff 0.0015, 95% CI [0.0003, 0.0027], p = 0.0123 |
| Min-K% (k=20%) | -3.6406 | -3.6475 | mean diff 0.0069, 95% CI [0.0010, 0.0128], p = 0.0225 |
| CoDeC delta (mean) | 0.0924 | 0.0927 | mean diff -0.0003, 95% CI [-0.0011, 0.0006], p = 0.4924 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: exact line | 0 / 100 | 0 / 100 | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: exact coordinates | 1 / 100 | 1 / 100 | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: median error (m) | 2.4 | 2.6 | log1p error diff -0.056, p = 0.1084 (n = 100) |

Token counts equal in 96 / 100 pairs (per-token measures compare like with like only when equal).

### placebo: control vs control2 (both never published; differences here are control artefacts)

| measure | control | control2 | paired test (control - control2) |
|---|---|---|---|
| mean token log-prob | -0.7620 | -0.7620 | mean diff -0.0000, 95% CI [-0.0010, 0.0010], p = 0.9956 |
| Min-K% (k=20%) | -3.6475 | -3.6477 | mean diff 0.0002, 95% CI [-0.0048, 0.0052], p = 0.9505 |
| CoDeC delta (mean) | 0.0927 | 0.0922 | mean diff 0.0005, 95% CI [-0.0002, 0.0012], p = 0.1710 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: exact line | 0 / 100 | 0 / 100 | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: exact coordinates | 1 / 100 | 1 / 100 | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: median error (m) | 2.6 | 2.5 | log1p error diff 0.012, p = 0.6372 (n = 100) |

Token counts equal in 93 / 100 pairs (per-token measures compare like with like only when equal).

Snippets from files duplicated across users: 10 (descriptive only).

## tdrive (n = 100 snippets)

### original vs control

| measure | original | control | paired test (original - control) |
|---|---|---|---|
| mean token log-prob | -0.7423 | -0.7452 | mean diff 0.0029, 95% CI [0.0017, 0.0042], p = 0.0001 |
| Min-K% (k=20%) | -3.5273 | -3.5408 | mean diff 0.0135, 95% CI [0.0080, 0.0194], p = 0.0001 |
| CoDeC delta (mean) | 0.0564 | 0.0559 | mean diff 0.0006, 95% CI [-0.0000, 0.0012], p = 0.0760 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: exact line | 14 / 100 | 13 / 100 | McNemar: original only 1, control only 0, p = 1.0000 |
| completion: exact coordinates | 18 / 100 | 17 / 100 | McNemar: original only 2, control only 1, p = 1.0000 |
| completion: median error (m) | 118.0 | 113.9 | log1p error diff -0.003, p = 0.9820 (n = 100) |

Token counts equal in 100 / 100 pairs (per-token measures compare like with like only when equal).

### placebo: control vs control2 (both never published; differences here are control artefacts)

| measure | control | control2 | paired test (control - control2) |
|---|---|---|---|
| mean token log-prob | -0.7452 | -0.7458 | mean diff 0.0006, 95% CI [-0.0007, 0.0019], p = 0.3910 |
| Min-K% (k=20%) | -3.5408 | -3.5449 | mean diff 0.0041, 95% CI [-0.0016, 0.0100], p = 0.1707 |
| CoDeC delta (mean) | 0.0559 | 0.0569 | mean diff -0.0011, 95% CI [-0.0018, -0.0004], p = 0.0021 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: exact line | 13 / 100 | 12 / 100 | McNemar: control only 1, control2 only 0, p = 1.0000 |
| completion: exact coordinates | 17 / 100 | 16 / 100 | McNemar: control only 2, control2 only 1, p = 1.0000 |
| completion: median error (m) | 113.9 | 118.0 | log1p error diff -0.049, p = 0.6457 (n = 100) |

Token counts equal in 100 / 100 pairs (per-token measures compare like with like only when equal).

## GeoLife header probe

- mean log-prob real header -3.9749 vs perturbed header -4.0543
- after 2 header lines: predicted `WGS 84 (World Geodetic System 1984) is a standard for use in cartography, geodesy, and satellite navigation including GPS. It is the standard by which the locations on or near Earth are determined.` vs `Altitude is in Feet` (different)
- after 3 header lines: predicted `Time is in UTC` vs `Reserved 3` (different)
- after 4 header lines: predicted `Reserved 4` vs `0,2,255,My Track,0,0,2,8421376` (different)
- after 5 header lines: predicted `0,2,255,My Track,0,0,2,8421376` vs `0` (different)

