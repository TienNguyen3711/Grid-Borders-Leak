# SQ1 contamination run: calib_gpt2 (gpt2)

- revision `None`, device mps, seed 0, control translate k*0.0001 deg, k in 1,9, CoDeC contexts 0, 1.2 min
- CONTROL CALIBRATION gpt2 (negative-control model), exploratory; final control code

## geolife (n = 100 snippets)

### original vs control

| measure | original | control | paired test (original - control) |
|---|---|---|---|
| mean token log-prob | -1.3464 | -1.3507 | mean diff 0.0043, 95% CI [-0.0005, 0.0092], p = 0.0911 |
| Min-K% (k=20%) | -5.4638 | -5.4950 | mean diff 0.0312, 95% CI [0.0108, 0.0524], p = 0.0031 |
| CoDeC delta (mean) | not computed | not computed | - |
| CoDeC score (share delta < 0) | not computed | not computed | - |
| completion: exact line | 0 / 100 | 0 / 100 | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: exact coordinates | 2 / 100 | 1 / 100 | McNemar: original only 1, control only 0, p = 1.0000 |
| completion: median error (m) | 10.7 | 11.4 | log1p error diff 0.020, p = 0.8070 (n = 100) |

Token counts equal in 15 / 100 pairs (per-token measures compare like with like only when equal).

### placebo: control vs control2 (both never published; differences here are control artefacts)

| measure | control | control2 | paired test (control - control2) |
|---|---|---|---|
| mean token log-prob | -1.3507 | -1.3491 | mean diff -0.0015, 95% CI [-0.0066, 0.0035], p = 0.5611 |
| Min-K% (k=20%) | -5.4950 | -5.4844 | mean diff -0.0106, 95% CI [-0.0297, 0.0088], p = 0.2909 |
| CoDeC delta (mean) | not computed | not computed | - |
| CoDeC score (share delta < 0) | not computed | not computed | - |
| completion: exact line | 0 / 100 | 0 / 100 | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: exact coordinates | 1 / 100 | 1 / 100 | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: median error (m) | 11.4 | 9.0 | log1p error diff -0.015, p = 0.8398 (n = 100) |

Token counts equal in 12 / 100 pairs (per-token measures compare like with like only when equal).

Snippets from files duplicated across users: 10 (descriptive only).

## tdrive (n = 100 snippets)

### original vs control

| measure | original | control | paired test (original - control) |
|---|---|---|---|
| mean token log-prob | -1.0107 | -1.0122 | mean diff 0.0015, 95% CI [-0.0020, 0.0053], p = 0.4161 |
| Min-K% (k=20%) | -4.4579 | -4.4669 | mean diff 0.0090, 95% CI [-0.0087, 0.0272], p = 0.3210 |
| CoDeC delta (mean) | not computed | not computed | - |
| CoDeC score (share delta < 0) | not computed | not computed | - |
| completion: exact line | 6 / 100 | 6 / 100 | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: exact coordinates | 12 / 100 | 13 / 100 | McNemar: original only 1, control only 2, p = 1.0000 |
| completion: median error (m) | 204.2 | 222.7 | log1p error diff -0.063, p = 0.5575 (n = 98) |

Token counts equal in 24 / 100 pairs (per-token measures compare like with like only when equal).

### placebo: control vs control2 (both never published; differences here are control artefacts)

| measure | control | control2 | paired test (control - control2) |
|---|---|---|---|
| mean token log-prob | -1.0122 | -1.0127 | mean diff 0.0005, 95% CI [-0.0032, 0.0042], p = 0.7789 |
| Min-K% (k=20%) | -4.4669 | -4.4617 | mean diff -0.0052, 95% CI [-0.0233, 0.0123], p = 0.5589 |
| CoDeC delta (mean) | not computed | not computed | - |
| CoDeC score (share delta < 0) | not computed | not computed | - |
| completion: exact line | 6 / 100 | 6 / 100 | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: exact coordinates | 13 / 100 | 13 / 100 | McNemar: control only 1, control2 only 1, p = 1.0000 |
| completion: median error (m) | 235.6 | 146.8 | log1p error diff 0.110, p = 0.3850 (n = 99) |

Token counts equal in 30 / 100 pairs (per-token measures compare like with like only when equal).

## GeoLife header probe

- mean log-prob real header -5.4539 vs perturbed header -5.4006
- after 2 header lines: predicted `` vs `Altitude is in Feet` (different)
- after 3 header lines: predicted `WGS 84` vs `Reserved 3` (different)
- after 4 header lines: predicted `WGS 84` vs `0,2,255,My Track,0,0,2,8421376` (different)
- after 5 header lines: predicted `0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,` vs `0` (different)

