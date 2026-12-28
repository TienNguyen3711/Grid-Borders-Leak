# SQ1 contamination run: qwen3_14b (Qwen/Qwen3-14B-Base)

- revision `0b0bd3732e2c374d483664439ea334928b65f304`, device mps, seed 0, control translate k*0.0001 deg, k in 1,9, CoDeC contexts 2, 88.1 min
- PILOT (exploratory)

## tdrive (n = 100 snippets)

### original vs control

| measure | original | control | paired test (original - control) |
|---|---|---|---|
| mean token log-prob | -0.4209 | -0.4212 | mean diff 0.0002, 95% CI [-0.0003, 0.0008], p = 0.4309 |
| Min-K% (k=20%) | -1.9449 | -1.9469 | mean diff 0.0020, 95% CI [-0.0012, 0.0053], p = 0.2406 |
| CoDeC delta (mean) | 0.0369 | 0.0368 | mean diff 0.0001, 95% CI [-0.0002, 0.0005], p = 0.5057 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: exact line | 13 / 100 | 13 / 100 | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: exact coordinates | 18 / 100 | 19 / 100 | McNemar: original only 0, control only 1, p = 1.0000 |
| completion: median error (m) | 80.6 | 92.0 | log1p error diff -0.003, p = 0.9464 (n = 100) |

Token counts equal in 57 / 100 pairs (per-token measures compare like with like only when equal).

### placebo: control vs control2 (both never published; differences here are control artefacts)

| measure | control | control2 | paired test (control - control2) |
|---|---|---|---|
| mean token log-prob | -0.4212 | -0.4212 | mean diff 0.0001, 95% CI [-0.0003, 0.0004], p = 0.7279 |
| Min-K% (k=20%) | -1.9469 | -1.9469 | mean diff -0.0000, 95% CI [-0.0023, 0.0022], p = 0.9771 |
| CoDeC delta (mean) | 0.0368 | 0.0368 | mean diff 0.0000, 95% CI [-0.0002, 0.0003], p = 0.7579 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: exact line | 13 / 100 | 12 / 100 | McNemar: control only 1, control2 only 0, p = 1.0000 |
| completion: exact coordinates | 19 / 100 | 17 / 100 | McNemar: control only 2, control2 only 0, p = 0.5000 |
| completion: median error (m) | 92.0 | 80.6 | log1p error diff -0.011, p = 0.6808 (n = 100) |

Token counts equal in 63 / 100 pairs (per-token measures compare like with like only when equal).

