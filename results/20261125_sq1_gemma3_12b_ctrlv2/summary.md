# SQ1 contamination run: gemma3_12b (google/gemma-3-12b-pt)

- revision `295efb63d01a7017928f273a94ebb86105c9526f`, device mps, seed 0, control translate k*0.0001 deg, k in 1,9, CoDeC contexts 2, 174.7 min
- PILOT (exploratory)

## geolife (n = 100 snippets)

### original vs control

| measure | original | control | paired test (original - control) |
|---|---|---|---|
| mean token log-prob | -0.3987 | -0.3990 | mean diff 0.0003, 95% CI [-0.0002, 0.0008], p = 0.2608 |
| Min-K% (k=20%) | -1.8078 | -1.8103 | mean diff 0.0025, 95% CI [-0.0001, 0.0051], p = 0.0591 |
| CoDeC delta (mean) | 0.0583 | 0.0583 | mean diff -0.0000, 95% CI [-0.0005, 0.0005], p = 0.9918 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: exact line | 0 / 100 | 0 / 100 | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: exact coordinates | 0 / 100 | 0 / 100 | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: median error (m) | 2.5 | 2.5 | log1p error diff 0.023, p = 0.2603 (n = 100) |

Token counts equal in 91 / 100 pairs (per-token measures compare like with like only when equal).

### placebo: control vs control2 (both never published; differences here are control artefacts)

| measure | control | control2 | paired test (control - control2) |
|---|---|---|---|
| mean token log-prob | -0.3990 | -0.3990 | mean diff 0.0000, 95% CI [-0.0005, 0.0006], p = 0.9331 |
| Min-K% (k=20%) | -1.8103 | -1.8101 | mean diff -0.0002, 95% CI [-0.0026, 0.0022], p = 0.8544 |
| CoDeC delta (mean) | 0.0583 | 0.0586 | mean diff -0.0003, 95% CI [-0.0009, 0.0002], p = 0.2556 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: exact line | 0 / 100 | 0 / 100 | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: exact coordinates | 0 / 100 | 0 / 100 | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: median error (m) | 2.5 | 2.4 | log1p error diff 0.017, p = 0.6122 (n = 100) |

Token counts equal in 93 / 100 pairs (per-token measures compare like with like only when equal).

Snippets from files duplicated across users: 10 (descriptive only).

## tdrive (n = 100 snippets)

### original vs control

| measure | original | control | paired test (original - control) |
|---|---|---|---|
| mean token log-prob | -0.4381 | -0.4386 | mean diff 0.0005, 95% CI [-0.0001, 0.0011], p = 0.1100 |
| Min-K% (k=20%) | -1.9952 | -1.9971 | mean diff 0.0019, 95% CI [-0.0014, 0.0050], p = 0.2522 |
| CoDeC delta (mean) | 0.0381 | 0.0382 | mean diff -0.0001, 95% CI [-0.0005, 0.0003], p = 0.6434 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: exact line | 14 / 100 | 13 / 100 | McNemar: original only 1, control only 0, p = 1.0000 |
| completion: exact coordinates | 19 / 100 | 18 / 100 | McNemar: original only 1, control only 0, p = 1.0000 |
| completion: median error (m) | 112.5 | 87.8 | log1p error diff 0.012, p = 0.6196 (n = 100) |

Token counts equal in 51 / 100 pairs (per-token measures compare like with like only when equal).

### placebo: control vs control2 (both never published; differences here are control artefacts)

| measure | control | control2 | paired test (control - control2) |
|---|---|---|---|
| mean token log-prob | -0.4386 | -0.4387 | mean diff 0.0000, 95% CI [-0.0004, 0.0006], p = 0.8761 |
| Min-K% (k=20%) | -1.9971 | -1.9980 | mean diff 0.0009, 95% CI [-0.0016, 0.0036], p = 0.4891 |
| CoDeC delta (mean) | 0.0382 | 0.0380 | mean diff 0.0002, 95% CI [-0.0001, 0.0005], p = 0.2501 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: exact line | 13 / 100 | 14 / 100 | McNemar: control only 0, control2 only 1, p = 1.0000 |
| completion: exact coordinates | 18 / 100 | 19 / 100 | McNemar: control only 0, control2 only 1, p = 1.0000 |
| completion: median error (m) | 87.8 | 111.1 | log1p error diff 0.007, p = 0.7725 (n = 100) |

Token counts equal in 60 / 100 pairs (per-token measures compare like with like only when equal).

## GeoLife header probe

- mean log-prob real header -3.5076 vs perturbed header -3.4171
- after 2 header lines: predicted `Geolife trajectory` vs `Altitude is in Feet` (different)
- after 3 header lines: predicted `The data is in the form of a CSV file.` vs `Reserved 3` (different)
- after 4 header lines: predicted `Reserved 4` vs `0,2,255,My Track,0,0,2,8421376` (different)
- after 5 header lines: predicted `0,2,255,My Track,0,0,2,8421376` vs `0` (different)

