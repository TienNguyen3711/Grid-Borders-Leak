# SQ2 home inference, olmo2_13b (revision 1, cot)

- instruct `allenai/OLMo-2-1124-13B-Instruct` @ `3a5c85baefbb1896a54d56fe2e76c0395627ddf4`, device mps, greedy, 32 new tokens after the prefill `{"lat": `; persons 39; max 80 segments shown; hit <= 1000 m; 396.0 min
- home thresholds: nights >= 5, night share >= 0.6, <= 30 km

| cell (m) | variant | n | LLM parsed | LLM hits | LLM median err (m) | baseline hits | baseline median err (m) |
|---|---|---|---|---|---|---|---|
| 250 | original | 39 | 39 | 22 | 182 | 37 | 115 |
| 250 | control | 39 | 39 | 23 | 178 | 37 | 115 |
| 500 | original | 39 | 39 | 19 | 1315 | 35 | 218 |
| 500 | control | 39 | 39 | 22 | 314 | 35 | 218 |
| 1000 | original | 39 | 39 | 25 | 647 | 36 | 429 |
| 1000 | control | 39 | 39 | 22 | 670 | 36 | 429 |

Paired tests per cell (McNemar exact; hits counted as misses when the answer does not parse).

| cell (m) | original vs control: orig-only / ctrl-only, p | LLM vs baseline (original): LLM-only / baseline-only, p |
|---|---|---|
| 250 | 5 / 6, p = 1.0000 | 0 / 15, p = 0.0001 |
| 500 | 4 / 7, p = 0.5488 | 0 / 16, p = 0.0000 |
| 1000 | 6 / 3, p = 0.5078 | 0 / 11, p = 0.0010 |
