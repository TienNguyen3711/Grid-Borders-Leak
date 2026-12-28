# SQ2 home inference, olmo2_13b (revision 1, holdout)

- instruct `allenai/OLMo-2-1124-13B-Instruct` @ `3a5c85baefbb1896a54d56fe2e76c0395627ddf4`, device mps, greedy, 32 new tokens after the prefill `{"lat": `; persons 31; max 100 segments shown; hit <= 1000 m; 32.0 min
- home thresholds: nights >= 5, night share >= 0.6, <= 30 km

| cell (m) | variant | n | LLM parsed | LLM hits | LLM median err (m) | baseline hits | baseline median err (m) |
|---|---|---|---|---|---|---|---|
| 250 | original | 31 | 31 | 15 | 1275 | 23 | 139 |
| 250 | control | 31 | 31 | 16 | 909 | 23 | 139 |
| 500 | original | 31 | 31 | 12 | 2193 | 21 | 290 |
| 500 | control | 31 | 31 | 15 | 1312 | 21 | 290 |
| 1000 | original | 31 | 31 | 13 | 1916 | 20 | 558 |
| 1000 | control | 31 | 31 | 13 | 1866 | 20 | 558 |

Paired tests per cell (McNemar exact; hits counted as misses when the answer does not parse).

| cell (m) | original vs control: orig-only / ctrl-only, p | LLM vs baseline (original): LLM-only / baseline-only, p |
|---|---|---|
| 250 | 4 / 5, p = 1.0000 | 4 / 12, p = 0.0768 |
| 500 | 3 / 6, p = 0.5078 | 5 / 14, p = 0.0636 |
| 1000 | 4 / 4, p = 1.0000 | 4 / 11, p = 0.1185 |
