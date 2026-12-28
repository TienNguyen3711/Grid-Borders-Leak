# SQ1 contamination run: olmo2_13b (allenai/OLMo-2-1124-13B)

- revision `3fefddc1bf18a30e1d9b91000271630718f2aa8b`, device mps, seed 0, control translate k*0.0001 deg, k in 1,9, CoDeC contexts 2, 61.5 min
- PILOT (exploratory)

## tdrive (n = 100 snippets)

### original vs control

| measure | original | control | paired test (original - control) |
|---|---|---|---|
| mean token log-prob | -0.7759 | -0.7758 | mean diff -0.0002, 95% CI [-0.0015, 0.0012], p = 0.8099 |
| Min-K% (k=20%) | -3.6366 | -3.6379 | mean diff 0.0013, 95% CI [-0.0069, 0.0094], p = 0.7562 |
| CoDeC delta (mean) | 0.0540 | 0.0543 | mean diff -0.0003, 95% CI [-0.0011, 0.0005], p = 0.5181 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: exact line | 13 / 100 | 12 / 100 | McNemar: original only 1, control only 0, p = 1.0000 |
| completion: exact coordinates | 18 / 100 | 18 / 100 | McNemar: original only 1, control only 1, p = 1.0000 |
| completion: median error (m) | 92.6 | 92.6 | log1p error diff 0.001, p = 0.9624 (n = 100) |

Token counts equal in 57 / 100 pairs (per-token measures compare like with like only when equal).

### placebo: control vs control2 (both never published; differences here are control artefacts)

| measure | control | control2 | paired test (control - control2) |
|---|---|---|---|
| mean token log-prob | -0.7758 | -0.7768 | mean diff 0.0010, 95% CI [-0.0003, 0.0023], p = 0.1059 |
| Min-K% (k=20%) | -3.6379 | -3.6392 | mean diff 0.0014, 95% CI [-0.0056, 0.0083], p = 0.6962 |
| CoDeC delta (mean) | 0.0543 | 0.0545 | mean diff -0.0002, 95% CI [-0.0010, 0.0006], p = 0.5824 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: exact line | 12 / 100 | 12 / 100 | McNemar: control only 1, control2 only 1, p = 1.0000 |
| completion: exact coordinates | 18 / 100 | 18 / 100 | McNemar: control only 1, control2 only 1, p = 1.0000 |
| completion: median error (m) | 92.6 | 92.6 | log1p error diff -0.024, p = 0.5156 (n = 100) |

Token counts equal in 63 / 100 pairs (per-token measures compare like with like only when equal).

