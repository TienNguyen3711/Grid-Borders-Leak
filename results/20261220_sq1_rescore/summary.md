# SQ1: secondary membership scores (post hoc design, new forward passes)

| model | snippets | largest absolute difference to the stored mean log-prob |
|---|---|---|
| llama31_8b | 1000 | 4.19e-07 |
| olmo2_13b | 1000 | 3.68e-07 |
| gemma3_12b | 1000 | 4.25e-08 |
| qwen3_14b | 1000 | 5.84e-07 |

Holm over the 8 Min-K%++ tests (original - control); all other rows unadjusted. Memorisation predicts a higher Min-K%++ and log-ratio and a lower loss / zlib for the original. control - control2 is the placebo.

| score | model | dataset | comparison | n | dz | 90% CI | p | Holm |
|---|---|---|---|---|---|---|---|---|
| Min-K%++ | llama31_8b | geolife | original - control | 500 | +0.002 | [-0.072, +0.075] | 0.9734 | 1.0000 |
| Min-K%++ | llama31_8b | geolife | original - control3 | 500 | -0.021 | [-0.095, +0.052] | 0.6253 | - |
| Min-K%++ | llama31_8b | geolife | control - control2 | 500 | +0.022 | [-0.051, +0.096] | 0.6240 | - |
| Min-K%++ | llama31_8b | tdrive | original - control | 500 | -0.064 | [-0.138, +0.009] | 0.1468 | 0.8807 |
| Min-K%++ | llama31_8b | tdrive | original - control3 | 500 | +0.026 | [-0.048, +0.100] | 0.5638 | - |
| Min-K%++ | llama31_8b | tdrive | control - control2 | 500 | +0.044 | [-0.029, +0.118] | 0.3271 | - |
| Min-K%++ | olmo2_13b | geolife | original - control | 500 | -0.008 | [-0.082, +0.066] | 0.8544 | 1.0000 |
| Min-K%++ | olmo2_13b | geolife | original - control3 | 500 | -0.026 | [-0.100, +0.048] | 0.5595 | - |
| Min-K%++ | olmo2_13b | geolife | control - control2 | 500 | -0.037 | [-0.111, +0.036] | 0.3985 | - |
| Min-K%++ | olmo2_13b | tdrive | original - control | 500 | -0.026 | [-0.099, +0.048] | 0.5680 | 1.0000 |
| Min-K%++ | olmo2_13b | tdrive | original - control3 | 500 | +0.109 | [+0.035, +0.182] | 0.0150 | - |
| Min-K%++ | olmo2_13b | tdrive | control - control2 | 500 | +0.019 | [-0.055, +0.093] | 0.6780 | - |
| Min-K%++ | gemma3_12b | geolife | original - control | 500 | -0.049 | [-0.123, +0.024] | 0.2675 | 1.0000 |
| Min-K%++ | gemma3_12b | geolife | original - control3 | 500 | -0.030 | [-0.103, +0.044] | 0.5065 | - |
| Min-K%++ | gemma3_12b | geolife | control - control2 | 500 | +0.081 | [+0.008, +0.155] | 0.0671 | - |
| Min-K%++ | gemma3_12b | tdrive | original - control | 500 | -0.104 | [-0.178, -0.030] | 0.0203 | 0.1624 |
| Min-K%++ | gemma3_12b | tdrive | original - control3 | 500 | -0.024 | [-0.097, +0.050] | 0.6010 | - |
| Min-K%++ | gemma3_12b | tdrive | control - control2 | 500 | +0.035 | [-0.039, +0.109] | 0.4301 | - |
| Min-K%++ | qwen3_14b | geolife | original - control | 500 | -0.040 | [-0.114, +0.033] | 0.3622 | 1.0000 |
| Min-K%++ | qwen3_14b | geolife | original - control3 | 500 | -0.084 | [-0.157, -0.010] | 0.0525 | - |
| Min-K%++ | qwen3_14b | geolife | control - control2 | 500 | +0.019 | [-0.055, +0.092] | 0.6772 | - |
| Min-K%++ | qwen3_14b | tdrive | original - control | 500 | -0.097 | [-0.171, -0.024] | 0.0303 | 0.2121 |
| Min-K%++ | qwen3_14b | tdrive | original - control3 | 500 | +0.036 | [-0.037, +0.110] | 0.4294 | - |
| Min-K%++ | qwen3_14b | tdrive | control - control2 | 500 | +0.038 | [-0.036, +0.112] | 0.3914 | - |
| loss / zlib | llama31_8b | geolife | original - control | 500 | -0.013 | [-0.087, +0.061] | 0.7641 | - |
| loss / zlib | llama31_8b | geolife | original - control3 | 500 | +0.019 | [-0.055, +0.092] | 0.6757 | - |
| loss / zlib | llama31_8b | geolife | control - control2 | 500 | +0.026 | [-0.048, +0.100] | 0.5557 | - |
| loss / zlib | llama31_8b | tdrive | original - control | 500 | -0.069 | [-0.143, +0.005] | 0.1279 | - |
| loss / zlib | llama31_8b | tdrive | original - control3 | 500 | -0.028 | [-0.102, +0.045] | 0.5257 | - |
| loss / zlib | llama31_8b | tdrive | control - control2 | 500 | +0.057 | [-0.016, +0.131] | 0.1978 | - |
| loss / zlib | olmo2_13b | geolife | original - control | 500 | +0.039 | [-0.035, +0.113] | 0.3918 | - |
| loss / zlib | olmo2_13b | geolife | original - control3 | 500 | +0.061 | [-0.013, +0.134] | 0.1811 | - |
| loss / zlib | olmo2_13b | geolife | control - control2 | 500 | +0.017 | [-0.056, +0.091] | 0.7022 | - |
| loss / zlib | olmo2_13b | tdrive | original - control | 500 | -0.018 | [-0.091, +0.056] | 0.6961 | - |
| loss / zlib | olmo2_13b | tdrive | original - control3 | 500 | -0.019 | [-0.092, +0.055] | 0.6859 | - |
| loss / zlib | olmo2_13b | tdrive | control - control2 | 500 | +0.050 | [-0.024, +0.124] | 0.2587 | - |
| loss / zlib | gemma3_12b | geolife | original - control | 500 | +0.045 | [-0.029, +0.118] | 0.3112 | - |
| loss / zlib | gemma3_12b | geolife | original - control3 | 500 | +0.005 | [-0.068, +0.079] | 0.9014 | - |
| loss / zlib | gemma3_12b | geolife | control - control2 | 500 | -0.046 | [-0.120, +0.028] | 0.3066 | - |
| loss / zlib | gemma3_12b | tdrive | original - control | 500 | -0.065 | [-0.138, +0.009] | 0.1520 | - |
| loss / zlib | gemma3_12b | tdrive | original - control3 | 500 | +0.004 | [-0.070, +0.077] | 0.9318 | - |
| loss / zlib | gemma3_12b | tdrive | control - control2 | 500 | +0.064 | [-0.010, +0.137] | 0.1528 | - |
| loss / zlib | qwen3_14b | geolife | original - control | 500 | +0.019 | [-0.055, +0.092] | 0.6802 | - |
| loss / zlib | qwen3_14b | geolife | original - control3 | 500 | +0.045 | [-0.029, +0.119] | 0.3125 | - |
| loss / zlib | qwen3_14b | geolife | control - control2 | 500 | -0.010 | [-0.083, +0.064] | 0.8273 | - |
| loss / zlib | qwen3_14b | tdrive | original - control | 500 | -0.050 | [-0.124, +0.024] | 0.2588 | - |
| loss / zlib | qwen3_14b | tdrive | original - control3 | 500 | -0.009 | [-0.083, +0.064] | 0.8295 | - |
| loss / zlib | qwen3_14b | tdrive | control - control2 | 500 | +0.050 | [-0.023, +0.124] | 0.2547 | - |
| log-ratio to OLMo 2 | llama31_8b | geolife | original - control | 500 | +0.036 | [-0.038, +0.109] | 0.4257 | - |
| log-ratio to OLMo 2 | llama31_8b | geolife | original - control3 | 500 | +0.043 | [-0.031, +0.116] | 0.3471 | - |
| log-ratio to OLMo 2 | llama31_8b | geolife | control - control2 | 500 | +0.015 | [-0.059, +0.089] | 0.7389 | - |
| log-ratio to OLMo 2 | llama31_8b | tdrive | original - control | 500 | +0.048 | [-0.025, +0.122] | 0.2825 | - |
| log-ratio to OLMo 2 | llama31_8b | tdrive | original - control3 | 500 | -0.008 | [-0.081, +0.066] | 0.8614 | - |
| log-ratio to OLMo 2 | llama31_8b | tdrive | control - control2 | 500 | +0.005 | [-0.069, +0.079] | 0.9113 | - |
| log-ratio to OLMo 2 | gemma3_12b | geolife | original - control | 500 | +0.012 | [-0.062, +0.085] | 0.8017 | - |
| log-ratio to OLMo 2 | gemma3_12b | geolife | original - control3 | 500 | +0.053 | [-0.020, +0.127] | 0.2386 | - |
| log-ratio to OLMo 2 | gemma3_12b | geolife | control - control2 | 500 | +0.044 | [-0.030, +0.117] | 0.3316 | - |
| log-ratio to OLMo 2 | gemma3_12b | tdrive | original - control | 500 | +0.054 | [-0.020, +0.127] | 0.2251 | - |
| log-ratio to OLMo 2 | gemma3_12b | tdrive | original - control3 | 500 | -0.056 | [-0.130, +0.018] | 0.2124 | - |
| log-ratio to OLMo 2 | gemma3_12b | tdrive | control - control2 | 500 | -0.014 | [-0.088, +0.060] | 0.7530 | - |
| log-ratio to OLMo 2 | qwen3_14b | geolife | original - control | 500 | +0.021 | [-0.053, +0.095] | 0.6377 | - |
| log-ratio to OLMo 2 | qwen3_14b | geolife | original - control3 | 500 | +0.024 | [-0.049, +0.098] | 0.5857 | - |
| log-ratio to OLMo 2 | qwen3_14b | geolife | control - control2 | 500 | +0.033 | [-0.041, +0.106] | 0.4712 | - |
| log-ratio to OLMo 2 | qwen3_14b | tdrive | original - control | 500 | +0.031 | [-0.043, +0.105] | 0.4820 | - |
| log-ratio to OLMo 2 | qwen3_14b | tdrive | original - control3 | 500 | -0.036 | [-0.110, +0.038] | 0.4214 | - |
| log-ratio to OLMo 2 | qwen3_14b | tdrive | control - control2 | 500 | -0.001 | [-0.074, +0.073] | 0.9857 | - |
