# SQ1 contamination run: calib_gpt2 (gpt2)

- revision `None`, device mps, seed 0, control translate 0.0002,0.0008 deg, CoDeC contexts 0, 1.0 min
- CONTROL CALIBRATION gpt2 (negative-control model), exploratory

## geolife (n = 100 snippet pairs)

| measure | original | control | paired test (original - control) |
|---|---|---|---|
| mean token log-prob | -1.3464 | -1.3648 | mean diff 0.0184, 95% CI [0.0119, 0.0250], p = 0.0001 |
| Min-K% (k=20%) | -5.4638 | -5.5650 | mean diff 0.1012, 95% CI [0.0745, 0.1284], p = 0.0001 |
| CoDeC delta (mean) | not computed | not computed | - |
| CoDeC score (share delta < 0) | not computed | not computed | - |
| completion: exact line | 0 / 100 | 0 / 100 | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: exact coordinates | 2 / 100 | 0 / 100 | McNemar: original only 2, control only 0, p = 0.5000 |
| completion: median error (m) | 10.7 | 10.3 | log1p error diff 0.034, p = 0.6802 (n = 100) |

Snippets from files duplicated across users: 10 (descriptive only).

## tdrive (n = 100 snippet pairs)

| measure | original | control | paired test (original - control) |
|---|---|---|---|
| mean token log-prob | -1.0107 | -1.0142 | mean diff 0.0035, 95% CI [-0.0007, 0.0079], p = 0.1100 |
| Min-K% (k=20%) | -4.4579 | -4.4781 | mean diff 0.0202, 95% CI [0.0007, 0.0400], p = 0.0491 |
| CoDeC delta (mean) | not computed | not computed | - |
| CoDeC score (share delta < 0) | not computed | not computed | - |
| completion: exact line | 6 / 100 | 6 / 100 | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: exact coordinates | 12 / 100 | 13 / 100 | McNemar: original only 3, control only 4, p = 1.0000 |
| completion: median error (m) | 198.5 | 125.9 | log1p error diff 0.051, p = 0.7452 (n = 97) |

## GeoLife header probe

- mean log-prob real header -5.4539 vs perturbed header -5.4006
- after 2 header lines: predicted `` vs `Altitude is in Feet` (different)
- after 3 header lines: predicted `WGS 84` vs `Reserved 3` (different)
- after 4 header lines: predicted `WGS 84` vs `0,2,255,My Track,0,0,2,8421376` (different)
- after 5 header lines: predicted `0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,` vs `0` (different)

