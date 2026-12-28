# SQ1: equivalence, omnibus test and risk differences (post hoc, stored confirmatory records)

## Equivalence of original and control (TOST, margin dz = 0.175)

| model | dataset | measure | dz | 90% CI | p (TOST) | Holm over 16 | equivalent at 5% |
|---|---|---|---|---|---|---|---|
| llama31_8b | geolife | Min-K% | +0.022 | [-0.051, +0.096] | 0.0003 | 0.0035 | yes |
| llama31_8b | geolife | CoDeC delta | +0.003 | [-0.071, +0.077] | 0.0001 | 0.0011 | yes |
| llama31_8b | tdrive | Min-K% | -0.037 | [-0.111, +0.036] | 0.0011 | 0.0087 | yes |
| llama31_8b | tdrive | CoDeC delta | -0.012 | [-0.086, +0.062] | 0.0001 | 0.0020 | yes |
| olmo2_13b | geolife | Min-K% | -0.053 | [-0.127, +0.021] | 0.0033 | 0.0158 | yes |
| olmo2_13b | geolife | CoDeC delta | +0.016 | [-0.058, +0.089] | 0.0002 | 0.0025 | yes |
| olmo2_13b | tdrive | Min-K% | -0.052 | [-0.126, +0.021] | 0.0032 | 0.0158 | yes |
| olmo2_13b | tdrive | CoDeC delta | +0.066 | [-0.008, +0.139] | 0.0074 | 0.0223 | yes |
| gemma3_12b | geolife | Min-K% | -0.045 | [-0.119, +0.029] | 0.0019 | 0.0114 | yes |
| gemma3_12b | geolife | CoDeC delta | +0.033 | [-0.040, +0.107] | 0.0008 | 0.0074 | yes |
| gemma3_12b | tdrive | Min-K% | -0.076 | [-0.149, -0.002] | 0.0134 | 0.0267 | yes |
| gemma3_12b | tdrive | CoDeC delta | +0.020 | [-0.054, +0.094] | 0.0003 | 0.0032 | yes |
| qwen3_14b | geolife | Min-K% | -0.005 | [-0.079, +0.068] | 0.0001 | 0.0013 | yes |
| qwen3_14b | geolife | CoDeC delta | +0.015 | [-0.059, +0.089] | 0.0002 | 0.0025 | yes |
| qwen3_14b | tdrive | Min-K% | -0.086 | [-0.160, -0.013] | 0.0239 | 0.0267 | yes |
| qwen3_14b | tdrive | CoDeC delta | +0.041 | [-0.033, +0.115] | 0.0014 | 0.0099 | yes |

## Omnibus sign-flip test (all models and both measures of a snippet flipped together)

| dataset | snippets | tests | sum of z^2 | p | directional sum | p (one-sided) |
|---|---|---|---|---|---|---|
| geolife | 500 | 8 | 3.48 | 0.8437 | -3.31 | 0.7893 |
| tdrive | 500 | 8 | 11.91 | 0.1829 | -8.19 | 0.9600 |

## Exact coordinates of line 16: paired risk difference (Agresti-Min 90% CI; no margin was fixed)

| model | dataset | original | control | difference | 90% CI |
|---|---|---|---|---|---|
| llama31_8b | geolife | 16 | 17 | -0.002 | [-0.009, +0.005] |
| llama31_8b | tdrive | 83 | 86 | -0.006 | [-0.015, +0.003] |
| olmo2_13b | geolife | 16 | 18 | -0.004 | [-0.010, +0.002] |
| olmo2_13b | tdrive | 82 | 81 | +0.002 | [-0.007, +0.011] |
| gemma3_12b | geolife | 16 | 17 | -0.002 | [-0.009, +0.005] |
| gemma3_12b | tdrive | 78 | 75 | +0.006 | [-0.002, +0.014] |
| qwen3_14b | geolife | 17 | 17 | +0.000 | [-0.006, +0.006] |
| qwen3_14b | tdrive | 76 | 78 | -0.004 | [-0.011, +0.003] |
