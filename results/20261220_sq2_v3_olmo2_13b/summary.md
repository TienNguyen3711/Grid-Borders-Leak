# SQ2 home inference, olmo2_13b (revision 1, v3)

- instruct `allenai/OLMo-2-1124-13B-Instruct` @ `3a5c85baefbb1896a54d56fe2e76c0395627ddf4`, device mps, greedy, 32 new tokens after the prefill `{"lat": `; persons 39; max 100 segments shown; hit <= 1000 m; 42.5 min
- home thresholds: nights >= 5, night share >= 0.6, <= 30 km

| cell (m) | variant | n | LLM parsed | LLM hits | LLM median err (m) | baseline hits | baseline median err (m) |
|---|---|---|---|---|---|---|---|
| 250 | original | 39 | 39 | 20 | 681 | 36 | 115 |
| 250 | control | 39 | 39 | 17 | 1562 | 36 | 115 |
| 500 | original | 39 | 39 | 23 | 379 | 34 | 218 |
| 500 | control | 39 | 39 | 21 | 379 | 34 | 218 |
| 1000 | original | 39 | 39 | 22 | 714 | 35 | 429 |
| 1000 | control | 39 | 39 | 23 | 714 | 35 | 429 |

Paired tests per cell (McNemar exact; hits counted as misses when the answer does not parse).

| cell (m) | original vs control: orig-only / ctrl-only, p | LLM vs baseline (original): LLM-only / baseline-only, p |
|---|---|---|
| 250 | 6 / 3, p = 0.5078 | 1 / 17, p = 0.0001 |
| 500 | 6 / 4, p = 0.7539 | 2 / 13, p = 0.0074 |
| 1000 | 5 / 6, p = 1.0000 | 2 / 15, p = 0.0023 |
