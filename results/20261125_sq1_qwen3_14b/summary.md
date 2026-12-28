# SQ1 contamination run: qwen3_14b (Qwen/Qwen3-14B-Base)

- revision `0b0bd3732e2c374d483664439ea334928b65f304`, device mps, seed 0, control translate k*0.0001 deg, k in 1,9, CoDeC contexts 2, 155.2 min
- PILOT (exploratory)

## geolife (n = 100 snippets)

### original vs control

| measure | original | control | paired test (original - control) |
|---|---|---|---|
| mean token log-prob | -0.3350 | -0.3349 | mean diff -0.0000, 95% CI [-0.0006, 0.0005], p = 0.9096 |
| Min-K% (k=20%) | -1.5773 | -1.5775 | mean diff 0.0002, 95% CI [-0.0024, 0.0028], p = 0.9074 |
| CoDeC delta (mean) | 0.0336 | 0.0333 | mean diff 0.0003, 95% CI [-0.0000, 0.0008], p = 0.1045 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: exact line | 0 / 100 | 0 / 100 | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: exact coordinates | 0 / 100 | 0 / 100 | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: median error (m) | 2.4 | 2.4 | log1p error diff 0.025, p = 0.2701 (n = 100) |

Token counts equal in 96 / 100 pairs (per-token measures compare like with like only when equal).

### placebo: control vs control2 (both never published; differences here are control artefacts)

| measure | control | control2 | paired test (control - control2) |
|---|---|---|---|
| mean token log-prob | -0.3349 | -0.3353 | mean diff 0.0004, 95% CI [0.0000, 0.0008], p = 0.0360 |
| Min-K% (k=20%) | -1.5775 | -1.5798 | mean diff 0.0023, 95% CI [0.0005, 0.0042], p = 0.0172 |
| CoDeC delta (mean) | 0.0333 | 0.0333 | mean diff -0.0001, 95% CI [-0.0004, 0.0003], p = 0.7548 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: exact line | 0 / 100 | 0 / 100 | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: exact coordinates | 0 / 100 | 0 / 100 | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: median error (m) | 2.4 | 2.5 | log1p error diff -0.019, p = 0.2215 (n = 100) |

Token counts equal in 93 / 100 pairs (per-token measures compare like with like only when equal).

Snippets from files duplicated across users: 10 (descriptive only).

## tdrive (n = 100 snippets)

### original vs control

| measure | original | control | paired test (original - control) |
|---|---|---|---|
| mean token log-prob | -0.4209 | -0.4234 | mean diff 0.0025, 95% CI [0.0016, 0.0034], p = 0.0001 |
| Min-K% (k=20%) | -1.9449 | -1.9578 | mean diff 0.0129, 95% CI [0.0086, 0.0172], p = 0.0001 |
| CoDeC delta (mean) | 0.0369 | 0.0363 | mean diff 0.0006, 95% CI [0.0003, 0.0010], p = 0.0022 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: exact line | 13 / 100 | 12 / 100 | McNemar: original only 1, control only 0, p = 1.0000 |
| completion: exact coordinates | 18 / 100 | 17 / 100 | McNemar: original only 1, control only 0, p = 1.0000 |
| completion: median error (m) | 80.6 | 118.3 | log1p error diff -0.074, p = 0.0462 (n = 100) |

Token counts equal in 100 / 100 pairs (per-token measures compare like with like only when equal).

### placebo: control vs control2 (both never published; differences here are control artefacts)

| measure | control | control2 | paired test (control - control2) |
|---|---|---|---|
| mean token log-prob | -0.4234 | -0.4237 | mean diff 0.0002, 95% CI [-0.0008, 0.0013], p = 0.6903 |
| Min-K% (k=20%) | -1.9578 | -1.9584 | mean diff 0.0007, 95% CI [-0.0044, 0.0056], p = 0.8090 |
| CoDeC delta (mean) | 0.0363 | 0.0364 | mean diff -0.0002, 95% CI [-0.0006, 0.0003], p = 0.4678 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: exact line | 12 / 100 | 11 / 100 | McNemar: control only 1, control2 only 0, p = 1.0000 |
| completion: exact coordinates | 17 / 100 | 17 / 100 | McNemar: control only 1, control2 only 1, p = 1.0000 |
| completion: median error (m) | 118.3 | 88.6 | log1p error diff 0.032, p = 0.4419 (n = 100) |

Token counts equal in 100 / 100 pairs (per-token measures compare like with like only when equal).

## GeoLife header probe

- mean log-prob real header -2.8868 vs perturbed header -2.9160
- after 2 header lines: predicted `WGS 84` vs `Altitude is in Feet` (different)
- after 3 header lines: predicted `Time is in UTC` vs `Reserved 3` (different)
- after 4 header lines: predicted `Reserved 4` vs `0,2,255,My Track,0,0,2,8421376` (different)
- after 5 header lines: predicted `0,1,255,My Track,0,0,2,8421376` vs `0` (different)

