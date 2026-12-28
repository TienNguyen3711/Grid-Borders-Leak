# SQ2 home inference, olmo2_13b (revision 1, v2)

- instruct `allenai/OLMo-2-1124-13B-Instruct` @ `3a5c85baefbb1896a54d56fe2e76c0395627ddf4`, device mps, greedy, 32 new tokens after the prefill `{"lat": `; persons 39; max 100 segments shown; hit <= 1000 m; 42.5 min
- home thresholds: nights >= 5, night share >= 0.6, <= 30 km

| cell (m) | variant | n | LLM parsed | LLM hits | LLM median err (m) | baseline hits | baseline median err (m) |
|---|---|---|---|---|---|---|---|
| 250 | original | 39 | 39 | 12 | 2285 | 36 | 115 |
| 250 | control | 39 | 39 | 11 | 2270 | 36 | 115 |
| 500 | original | 39 | 39 | 12 | 3128 | 34 | 218 |
| 500 | control | 39 | 39 | 15 | 1599 | 34 | 218 |
| 1000 | original | 39 | 39 | 16 | 1955 | 35 | 429 |
| 1000 | control | 39 | 39 | 14 | 1871 | 35 | 429 |

Paired tests per cell (McNemar exact; hits counted as misses when the answer does not parse).

| cell (m) | original vs control: orig-only / ctrl-only, p | LLM vs baseline (original): LLM-only / baseline-only, p |
|---|---|---|
| 250 | 6 / 5, p = 1.0000 | 0 / 24, p = 0.0000 |
| 500 | 6 / 9, p = 0.6072 | 0 / 22, p = 0.0000 |
| 1000 | 7 / 5, p = 0.7744 | 0 / 19, p = 0.0000 |
