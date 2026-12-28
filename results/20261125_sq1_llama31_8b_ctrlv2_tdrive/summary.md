# SQ1 contamination run: llama31_8b (meta-llama/Llama-3.1-8B)

- revision `d04e592bb4f6aa9cfee91e2e20afa771667e1d4b`, device mps, seed 0, control translate k*0.0001 deg, k in 1,9, CoDeC contexts 2, 35.6 min
- PILOT (exploratory)

## tdrive (n = 100 snippets)

### original vs control

| measure | original | control | paired test (original - control) |
|---|---|---|---|
| mean token log-prob | -0.7423 | -0.7425 | mean diff 0.0002, 95% CI [-0.0009, 0.0014], p = 0.6709 |
| Min-K% (k=20%) | -3.5273 | -3.5288 | mean diff 0.0015, 95% CI [-0.0049, 0.0082], p = 0.6623 |
| CoDeC delta (mean) | 0.0564 | 0.0566 | mean diff -0.0002, 95% CI [-0.0009, 0.0005], p = 0.5923 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: original only 0, control only 0, p = 1.0000 |
| completion: exact line | 14 / 100 | 12 / 100 | McNemar: original only 2, control only 0, p = 0.5000 |
| completion: exact coordinates | 18 / 100 | 17 / 100 | McNemar: original only 1, control only 0, p = 1.0000 |
| completion: median error (m) | 118.0 | 118.0 | log1p error diff 0.006, p = 0.7848 (n = 100) |

Token counts equal in 57 / 100 pairs (per-token measures compare like with like only when equal).

### placebo: control vs control2 (both never published; differences here are control artefacts)

| measure | control | control2 | paired test (control - control2) |
|---|---|---|---|
| mean token log-prob | -0.7425 | -0.7424 | mean diff -0.0001, 95% CI [-0.0010, 0.0007], p = 0.7957 |
| Min-K% (k=20%) | -3.5288 | -3.5263 | mean diff -0.0025, 95% CI [-0.0081, 0.0030], p = 0.3815 |
| CoDeC delta (mean) | 0.0566 | 0.0566 | mean diff 0.0000, 95% CI [-0.0006, 0.0007], p = 0.9191 |
| CoDeC score (share delta < 0) | 0.0% | 0.0% | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: exact line | 12 / 100 | 12 / 100 | McNemar: control only 0, control2 only 0, p = 1.0000 |
| completion: exact coordinates | 17 / 100 | 16 / 100 | McNemar: control only 1, control2 only 0, p = 1.0000 |
| completion: median error (m) | 118.0 | 118.0 | log1p error diff -0.013, p = 0.7822 (n = 100) |

Token counts equal in 63 / 100 pairs (per-token measures compare like with like only when equal).

