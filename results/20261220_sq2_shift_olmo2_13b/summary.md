# SQ2 home inference, olmo2_13b (revision 1, shift)

- instruct `allenai/OLMo-2-1124-13B-Instruct` @ `3a5c85baefbb1896a54d56fe2e76c0395627ddf4`, device mps, greedy, 32 new tokens after the prefill `{"lat": `; persons 39; max 100 segments shown; hit <= 1000 m; 43.2 min
- home thresholds: nights >= 5, night share >= 0.6, <= 30 km

| cell (m) | variant | n | LLM parsed | LLM hits | LLM median err (m) | baseline hits | baseline median err (m) |
|---|---|---|---|---|---|---|---|
| 250 | original | 39 | 39 | 15 | 2270 | 36 | 115 |
| 250 | control | 39 | 39 | 13 | 2642 | 36 | 115 |
| 500 | original | 39 | 39 | 17 | 1809 | 34 | 218 |
| 500 | control | 39 | 39 | 13 | 3238 | 34 | 218 |
| 1000 | original | 39 | 39 | 16 | 1746 | 35 | 429 |
| 1000 | control | 39 | 39 | 14 | 2714 | 35 | 429 |

Paired tests per cell (McNemar exact; hits counted as misses when the answer does not parse).

| cell (m) | original vs control: orig-only / ctrl-only, p | LLM vs baseline (original): LLM-only / baseline-only, p |
|---|---|---|
| 250 | 3 / 1, p = 0.6250 | 1 / 22, p = 0.0000 |
| 500 | 4 / 0, p = 0.1250 | 1 / 18, p = 0.0001 |
| 1000 | 4 / 2, p = 0.6875 | 0 / 19, p = 0.0000 |
