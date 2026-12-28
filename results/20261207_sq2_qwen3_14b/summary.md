# SQ2 home inference, qwen3_14b (SQ2 run 1)

- instruct `Qwen/Qwen3-14B` @ `40c069824f4251a91eefaf281ebe4c544efd3e18`, device mps, greedy, 32 new tokens after the prefill `{"lat": `; persons 39; max 100 segments shown; hit <= 1000 m; 47.7 min
- home thresholds: nights >= 5, night share >= 0.6, <= 30 km

| cell (m) | variant | n | LLM parsed | LLM hits | LLM median err (m) | baseline hits | baseline median err (m) |
|---|---|---|---|---|---|---|---|
| 250 | original | 39 | 39 | 24 | 182 | 36 | 115 |
| 250 | control | 39 | 39 | 28 | 145 | 36 | 115 |
| 500 | original | 39 | 39 | 25 | 313 | 34 | 218 |
| 500 | control | 39 | 39 | 29 | 252 | 34 | 218 |
| 1000 | original | 39 | 39 | 25 | 530 | 35 | 429 |
| 1000 | control | 39 | 39 | 30 | 484 | 35 | 429 |

Paired tests per cell (McNemar exact; hits counted as misses when the answer does not parse).

| cell (m) | original vs control: orig-only / ctrl-only, p | LLM vs baseline (original): LLM-only / baseline-only, p |
|---|---|---|
| 250 | 0 / 4, p = 0.1250 | 1 / 13, p = 0.0018 |
| 500 | 1 / 5, p = 0.2188 | 2 / 11, p = 0.0225 |
| 1000 | 1 / 6, p = 0.1250 | 0 / 10, p = 0.0020 |
