# SQ1 contamination run: calib_gpt2 (gpt2)

- revision `None`, device mps, seed 0, control translate k*0.0001 deg, k in 1,9, CoDeC contexts 0, 0.8 min
- CONTROL CALIBRATION gpt2 (negative-control model), exploratory

## geolife (n = 100 snippet pairs)

| measure | original | control | paired test (original - control) |
|---|---|---|---|
| mean token log-prob | -1.3464 | -1.3507 | mean diff 0.0043, 95% CI [-0.0004, 0.0092], p = 0.0861 |
| Min-K% (k=20%) | -5.4638 | -5.4950 | mean diff 0.0312, 95% CI [0.0108, 0.0524], p = 0.0030 |
| CoDeC delta (mean) | not computed | not computed | - |
| CoDeC score (share delta < 0) | not computed | not computed | - |
| completion: exact line | 0 / 100 | 0 / 100 | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: exact coordinates | 2 / 100 | 1 / 100 | McNemar: original only 1, control only 0, p = 1.0000 |
| completion: median error (m) | 10.7 | 11.4 | log1p error diff 0.025, p = 0.7610 (n = 100) |

Snippets from files duplicated across users: 10 (descriptive only).

## tdrive (n = 100 snippet pairs)

| measure | original | control | paired test (original - control) |
|---|---|---|---|
| mean token log-prob | -1.0107 | -1.0132 | mean diff 0.0025, 95% CI [-0.0013, 0.0062], p = 0.1976 |
| Min-K% (k=20%) | -4.4579 | -4.4656 | mean diff 0.0077, 95% CI [-0.0096, 0.0252], p = 0.3958 |
| CoDeC delta (mean) | not computed | not computed | - |
| CoDeC score (share delta < 0) | not computed | not computed | - |
| completion: exact line | 6 / 100 | 8 / 100 | McNemar: original only 0, control only 2, p = 0.5000 |
| completion: exact coordinates | 12 / 100 | 14 / 100 | McNemar: original only 2, control only 4, p = 0.6875 |
| completion: median error (m) | 204.2 | 168.7 | log1p error diff 0.030, p = 0.8446 (n = 98) |

## GeoLife header probe

- mean log-prob real header -5.4539 vs perturbed header -5.4006
- after 2 header lines: predicted `` vs `Altitude is in Feet` (different)
- after 3 header lines: predicted `WGS 84` vs `Reserved 3` (different)
- after 4 header lines: predicted `WGS 84` vs `0,2,255,My Track,0,0,2,8421376` (different)
- after 5 header lines: predicted `0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,` vs `0` (different)

