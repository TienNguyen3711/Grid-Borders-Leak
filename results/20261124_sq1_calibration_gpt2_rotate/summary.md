# SQ1 contamination run: calib_gpt2 (gpt2)

- revision `None`, device mps, seed 0, control rotate, CoDeC contexts 0, 0.8 min
- CONTROL CALIBRATION gpt2 (negative-control model), exploratory

## geolife (n = 100 snippet pairs)

| measure | original | control | paired test (original - control) |
|---|---|---|---|
| mean token log-prob | -1.3464 | -1.4082 | mean diff 0.0618, 95% CI [0.0392, 0.0876], p = 0.0001 |
| Min-K% (k=20%) | -5.4638 | -5.6240 | mean diff 0.1602, 95% CI [0.1110, 0.2168], p = 0.0001 |
| CoDeC delta (mean) | not computed | not computed | - |
| CoDeC score (share delta < 0) | not computed | not computed | - |
| completion: exact line | 0 / 100 | 0 / 100 | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: exact coordinates | 2 / 100 | 0 / 100 | McNemar: original only 2, control only 0, p = 0.5000 |
| completion: median error (m) | 10.7 | 9.1 | log1p error diff -0.059, p = 0.5187 (n = 100) |

Snippets from files duplicated across users: 10 (descriptive only).

## tdrive (n = 100 snippet pairs)

| measure | original | control | paired test (original - control) |
|---|---|---|---|
| mean token log-prob | -1.0107 | -1.0279 | mean diff 0.0172, 95% CI [0.0116, 0.0229], p = 0.0001 |
| Min-K% (k=20%) | -4.4579 | -4.5236 | mean diff 0.0657, 95% CI [0.0422, 0.0898], p = 0.0001 |
| CoDeC delta (mean) | not computed | not computed | - |
| CoDeC score (share delta < 0) | not computed | not computed | - |
| completion: exact line | 6 / 100 | 7 / 100 | McNemar: original only 0, control only 1, p = 1.0000 |
| completion: exact coordinates | 12 / 100 | 13 / 100 | McNemar: original only 2, control only 3, p = 1.0000 |
| completion: median error (m) | 204.2 | 206.6 | log1p error diff -0.145, p = 0.2509 (n = 98) |

## GeoLife header probe

- mean log-prob real header -5.4539 vs perturbed header -5.4006
- after 2 header lines: predicted `` vs `Altitude is in Feet` (different)
- after 3 header lines: predicted `WGS 84` vs `Reserved 3` (different)
- after 4 header lines: predicted `WGS 84` vs `0,2,255,My Track,0,0,2,8421376` (different)
- after 5 header lines: predicted `0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,` vs `0` (different)

