# SQ2 home inference, olmo2_13b (revision 1, v1)

- instruct `allenai/OLMo-2-1124-13B-Instruct` @ `3a5c85baefbb1896a54d56fe2e76c0395627ddf4`, device mps, greedy, 32 new tokens after the prefill `{"lat": `; persons 39; max 100 segments shown; hit <= 1000 m; 42.4 min
- home thresholds: nights >= 5, night share >= 0.6, <= 30 km

| cell (m) | variant | n | LLM parsed | LLM hits | LLM median err (m) | baseline hits | baseline median err (m) |
|---|---|---|---|---|---|---|---|
| 250 | original | 39 | 39 | 15 | 2270 | 36 | 115 |
| 250 | control | 39 | 39 | 18 | 1274 | 36 | 115 |
| 500 | original | 39 | 39 | 18 | 1599 | 34 | 218 |
| 500 | control | 39 | 39 | 21 | 453 | 34 | 218 |
| 1000 | original | 39 | 39 | 19 | 1450 | 35 | 429 |
| 1000 | control | 39 | 39 | 17 | 1718 | 35 | 429 |

Paired tests per cell (McNemar exact; hits counted as misses when the answer does not parse).

| cell (m) | original vs control: orig-only / ctrl-only, p | LLM vs baseline (original): LLM-only / baseline-only, p |
|---|---|---|
| 250 | 3 / 6, p = 0.5078 | 1 / 22, p = 0.0000 |
| 500 | 3 / 6, p = 0.5078 | 2 / 18, p = 0.0004 |
| 1000 | 6 / 4, p = 0.7539 | 1 / 17, p = 0.0001 |
