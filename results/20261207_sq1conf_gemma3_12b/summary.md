# SQ1 contamination run: gemma3_12b (google/gemma-3-12b-pt)

- revision `295efb63d01a7017928f273a94ebb86105c9526f`, device mps, seed 1, control translate k*0.0001 deg, k in 1,9, CoDeC contexts 5, 1458.8 min
- CONFIRMATORY

## geolife (n = 500 snippets)

### original vs control

| measure | original | control | paired test (original - control) |
|---|---|---|---|
| mean token log-prob | -0.3796 | -0.3795 | mean diff -0.0002, 95% CI [-0.0004, 0.0001], p = 0.2557 |
| Min-K% (k=20%) | -1.7635 | -1.7629 | mean diff -0.0006, 95% CI [-0.0017, 0.0006], p = 0.3106 |
| CoDeC delta (mean) | 0.0583 | 0.0582 | mean diff 0.0001, 95% CI [-0.0001, 0.0003], p = 0.4547 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: exact line | 11 / 500 | 10 / 500 | McNemar: original only 2, control only 1, p = 1.0000 |
| completion: exact coordinates | 16 / 500 | 17 / 500 | McNemar: original only 1, control only 2, p = 1.0000 |
| completion: median error (m) | 2.1 | 2.0 | log1p error diff -0.003, p = 0.7869 (n = 500) |

Token counts equal in 461 / 500 pairs (per-token measures compare like with like only when equal).

### placebo: control vs control2 (both never published; differences here are control artefacts)

| measure | control | control2 | paired test (control - control2) |
|---|---|---|---|
| mean token log-prob | -0.3795 | -0.3796 | mean diff 0.0001, 95% CI [-0.0002, 0.0004], p = 0.5749 |
| Min-K% (k=20%) | -1.7629 | -1.7634 | mean diff 0.0004, 95% CI [-0.0007, 0.0016], p = 0.4380 |
| CoDeC delta (mean) | 0.0582 | 0.0581 | mean diff 0.0000, 95% CI [-0.0002, 0.0003], p = 0.7190 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: exact line | 10 / 500 | 10 / 500 | McNemar: control only 1, control2 only 1, p = 1.0000 |
| completion: exact coordinates | 17 / 500 | 15 / 500 | McNemar: control only 2, control2 only 0, p = 0.5000 |
| completion: median error (m) | 2.0 | 2.0 | log1p error diff 0.003, p = 0.7820 (n = 500) |

Token counts equal in 464 / 500 pairs (per-token measures compare like with like only when equal).

Snippets from files duplicated across users: 45 (descriptive only).

## tdrive (n = 500 snippets)

### original vs control

| measure | original | control | paired test (original - control) |
|---|---|---|---|
| mean token log-prob | -0.4497 | -0.4495 | mean diff -0.0002, 95% CI [-0.0005, 0.0001], p = 0.1377 |
| Min-K% (k=20%) | -2.0328 | -2.0317 | mean diff -0.0012, 95% CI [-0.0026, 0.0002], p = 0.0939 |
| CoDeC delta (mean) | 0.0398 | 0.0398 | mean diff 0.0000, 95% CI [-0.0001, 0.0002], p = 0.6561 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: exact line | 53 / 500 | 52 / 500 | McNemar: original only 1, control only 0, p = 1.0000 |
| completion: exact coordinates | 78 / 500 | 75 / 500 | McNemar: original only 4, control only 1, p = 0.3750 |
| completion: median error (m) | 252.1 | 299.4 | log1p error diff -0.042, p = 0.0309 (n = 500) |

Token counts equal in 284 / 500 pairs (per-token measures compare like with like only when equal).

### placebo: control vs control2 (both never published; differences here are control artefacts)

| measure | control | control2 | paired test (control - control2) |
|---|---|---|---|
| mean token log-prob | -0.4495 | -0.4496 | mean diff 0.0001, 95% CI [-0.0001, 0.0003], p = 0.3873 |
| Min-K% (k=20%) | -2.0317 | -2.0317 | mean diff 0.0001, 95% CI [-0.0011, 0.0012], p = 0.9131 |
| CoDeC delta (mean) | 0.0398 | 0.0398 | mean diff -0.0000, 95% CI [-0.0002, 0.0002], p = 0.9442 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: exact line | 52 / 500 | 52 / 500 | McNemar: control only 1, control2 only 1, p = 1.0000 |
| completion: exact coordinates | 75 / 500 | 74 / 500 | McNemar: control only 3, control2 only 2, p = 1.0000 |
| completion: median error (m) | 299.4 | 273.4 | log1p error diff 0.040, p = 0.0789 (n = 500) |

Token counts equal in 313 / 500 pairs (per-token measures compare like with like only when equal).

## GeoLife header probe

- mean log-prob real header -3.5076 vs perturbed header -3.4171
- after 2 header lines: predicted `Geolife trajectory` vs `Altitude is in Feet` (different)
- after 3 header lines: predicted `The data is in the form of a CSV file.` vs `Reserved 3` (different)
- after 4 header lines: predicted `Reserved 4` vs `0,2,255,My Track,0,0,2,8421376` (different)
- after 5 header lines: predicted `0,2,255,My Track,0,0,2,8421376` vs `0` (different)

