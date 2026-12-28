# SQ1 contamination run: qwen3_14b (Qwen/Qwen3-14B-Base)

- revision `0b0bd3732e2c374d483664439ea334928b65f304`, device mps, seed 1, control translate k*0.0001 deg, k in 1,9, CoDeC contexts 5, 1504.8 min
- CONFIRMATORY

## geolife (n = 500 snippets)

### original vs control

| measure | original | control | paired test (original - control) |
|---|---|---|---|
| mean token log-prob | -0.3168 | -0.3167 | mean diff -0.0000, 95% CI [-0.0002, 0.0002], p = 0.6701 |
| Min-K% (k=20%) | -1.5167 | -1.5167 | mean diff -0.0001, 95% CI [-0.0010, 0.0009], p = 0.9092 |
| CoDeC delta (mean) | 0.0332 | 0.0332 | mean diff 0.0000, 95% CI [-0.0001, 0.0002], p = 0.7396 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: exact line | 12 / 500 | 11 / 500 | McNemar: original only 1, control only 0, p = 1.0000 |
| completion: exact coordinates | 17 / 500 | 17 / 500 | McNemar: original only 1, control only 1, p = 1.0000 |
| completion: median error (m) | 2.0 | 1.9 | log1p error diff -0.000, p = 0.9798 (n = 500) |

Token counts equal in 461 / 500 pairs (per-token measures compare like with like only when equal).

### placebo: control vs control2 (both never published; differences here are control artefacts)

| measure | control | control2 | paired test (control - control2) |
|---|---|---|---|
| mean token log-prob | -0.3167 | -0.3167 | mean diff -0.0001, 95% CI [-0.0002, 0.0001], p = 0.5756 |
| Min-K% (k=20%) | -1.5167 | -1.5164 | mean diff -0.0003, 95% CI [-0.0012, 0.0006], p = 0.5148 |
| CoDeC delta (mean) | 0.0332 | 0.0331 | mean diff 0.0000, 95% CI [-0.0002, 0.0002], p = 0.8520 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: exact line | 11 / 500 | 12 / 500 | McNemar: control only 0, control2 only 1, p = 1.0000 |
| completion: exact coordinates | 17 / 500 | 19 / 500 | McNemar: control only 0, control2 only 2, p = 0.5000 |
| completion: median error (m) | 1.9 | 2.0 | log1p error diff -0.005, p = 0.6407 (n = 500) |

Token counts equal in 464 / 500 pairs (per-token measures compare like with like only when equal).

Snippets from files duplicated across users: 45 (descriptive only).

## tdrive (n = 500 snippets)

### original vs control

| measure | original | control | paired test (original - control) |
|---|---|---|---|
| mean token log-prob | -0.4331 | -0.4328 | mean diff -0.0003, 95% CI [-0.0005, -0.0001], p = 0.0175 |
| Min-K% (k=20%) | -1.9832 | -1.9819 | mean diff -0.0013, 95% CI [-0.0026, -0.0000], p = 0.0540 |
| CoDeC delta (mean) | 0.0376 | 0.0376 | mean diff 0.0001, 95% CI [-0.0001, 0.0002], p = 0.3648 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: exact line | 51 / 500 | 54 / 500 | McNemar: original only 0, control only 3, p = 0.2500 |
| completion: exact coordinates | 76 / 500 | 78 / 500 | McNemar: original only 1, control only 3, p = 0.6250 |
| completion: median error (m) | 281.8 | 294.3 | log1p error diff 0.005, p = 0.8058 (n = 500) |

Token counts equal in 284 / 500 pairs (per-token measures compare like with like only when equal).

### placebo: control vs control2 (both never published; differences here are control artefacts)

| measure | control | control2 | paired test (control - control2) |
|---|---|---|---|
| mean token log-prob | -0.4328 | -0.4330 | mean diff 0.0001, 95% CI [-0.0000, 0.0003], p = 0.0930 |
| Min-K% (k=20%) | -1.9819 | -1.9822 | mean diff 0.0003, 95% CI [-0.0007, 0.0013], p = 0.5540 |
| CoDeC delta (mean) | 0.0376 | 0.0376 | mean diff -0.0001, 95% CI [-0.0002, 0.0001], p = 0.2600 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: exact line | 54 / 500 | 53 / 500 | McNemar: control only 2, control2 only 1, p = 1.0000 |
| completion: exact coordinates | 78 / 500 | 76 / 500 | McNemar: control only 4, control2 only 2, p = 0.6875 |
| completion: median error (m) | 294.3 | 287.6 | log1p error diff -0.002, p = 0.9368 (n = 500) |

Token counts equal in 313 / 500 pairs (per-token measures compare like with like only when equal).

## GeoLife header probe

- mean log-prob real header -2.8868 vs perturbed header -2.9160
- after 2 header lines: predicted `WGS 84` vs `Altitude is in Feet` (different)
- after 3 header lines: predicted `Time is in UTC` vs `Reserved 3` (different)
- after 4 header lines: predicted `Reserved 4` vs `0,2,255,My Track,0,0,2,8421376` (different)
- after 5 header lines: predicted `0,1,255,My Track,0,0,2,8421376` vs `0` (different)

