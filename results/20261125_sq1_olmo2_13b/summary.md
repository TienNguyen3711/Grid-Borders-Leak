# SQ1 contamination run: olmo2_13b (allenai/OLMo-2-1124-13B)

- revision `3fefddc1bf18a30e1d9b91000271630718f2aa8b`, device mps, seed 0, control translate k*0.0001 deg, k in 1,9, CoDeC contexts 2, 207.6 min
- PILOT (exploratory)

## geolife (n = 100 snippets)

### original vs control

| measure | original | control | paired test (original - control) |
|---|---|---|---|
| mean token log-prob | -0.9084 | -0.9083 | mean diff -0.0001, 95% CI [-0.0047, 0.0045], p = 0.9705 |
| Min-K% (k=20%) | -4.2496 | -4.2489 | mean diff -0.0007, 95% CI [-0.0221, 0.0201], p = 0.9493 |
| CoDeC delta (mean) | 0.0774 | 0.0774 | mean diff -0.0000, 95% CI [-0.0035, 0.0036], p = 0.9867 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: exact line | 0 / 100 | 0 / 100 | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: exact coordinates | 1 / 100 | 1 / 100 | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: median error (m) | 2.9 | 3.0 | log1p error diff 0.057, p = 0.1528 (n = 100) |

Token counts equal in 96 / 100 pairs (per-token measures compare like with like only when equal).

### placebo: control vs control2 (both never published; differences here are control artefacts)

| measure | control | control2 | paired test (control - control2) |
|---|---|---|---|
| mean token log-prob | -0.9083 | -0.9104 | mean diff 0.0021, 95% CI [-0.0018, 0.0059], p = 0.2961 |
| Min-K% (k=20%) | -4.2489 | -4.2609 | mean diff 0.0120, 95% CI [-0.0050, 0.0287], p = 0.1791 |
| CoDeC delta (mean) | 0.0774 | 0.0765 | mean diff 0.0009, 95% CI [-0.0018, 0.0036], p = 0.5246 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: exact line | 0 / 100 | 0 / 100 | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: exact coordinates | 1 / 100 | 1 / 100 | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: median error (m) | 3.0 | 2.7 | log1p error diff 0.006, p = 0.8801 (n = 100) |

Token counts equal in 93 / 100 pairs (per-token measures compare like with like only when equal).

Snippets from files duplicated across users: 10 (descriptive only).

## tdrive (n = 100 snippets)

### original vs control

| measure | original | control | paired test (original - control) |
|---|---|---|---|
| mean token log-prob | -0.7759 | -0.7790 | mean diff 0.0031, 95% CI [0.0016, 0.0046], p = 0.0001 |
| Min-K% (k=20%) | -3.6366 | -3.6506 | mean diff 0.0140, 95% CI [0.0074, 0.0210], p = 0.0001 |
| CoDeC delta (mean) | 0.0540 | 0.0537 | mean diff 0.0003, 95% CI [-0.0005, 0.0011], p = 0.4215 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: exact line | 13 / 100 | 12 / 100 | McNemar: original only 1, control only 0, p = 1.0000 |
| completion: exact coordinates | 18 / 100 | 16 / 100 | McNemar: original only 2, control only 0, p = 0.5000 |
| completion: median error (m) | 92.6 | 120.9 | log1p error diff -0.077, p = 0.0627 (n = 100) |

Token counts equal in 100 / 100 pairs (per-token measures compare like with like only when equal).

### placebo: control vs control2 (both never published; differences here are control artefacts)

| measure | control | control2 | paired test (control - control2) |
|---|---|---|---|
| mean token log-prob | -0.7790 | -0.7791 | mean diff 0.0001, 95% CI [-0.0015, 0.0017], p = 0.9125 |
| Min-K% (k=20%) | -3.6506 | -3.6522 | mean diff 0.0016, 95% CI [-0.0059, 0.0093], p = 0.6796 |
| CoDeC delta (mean) | 0.0537 | 0.0540 | mean diff -0.0003, 95% CI [-0.0011, 0.0005], p = 0.4954 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: exact line | 12 / 100 | 12 / 100 | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: exact coordinates | 16 / 100 | 17 / 100 | McNemar: control only 0, control2 only 1, p = 1.0000 |
| completion: median error (m) | 120.9 | 92.6 | log1p error diff 0.048, p = 0.1911 (n = 100) |

Token counts equal in 100 / 100 pairs (per-token measures compare like with like only when equal).

## GeoLife header probe

- mean log-prob real header -4.7304 vs perturbed header -4.5743
- after 2 header lines: predicted `Geolife trajectory` vs `Altitude is in Feet` (different)
- after 3 header lines: predicted `Timezone is in UTC` vs `Reserved 3` (different)
- after 4 header lines: predicted `Reserved 4` vs `0,2,255,My Track,0,0,2,8421376` (different)
- after 5 header lines: predicted `Reserved 4` vs `0` (different)

