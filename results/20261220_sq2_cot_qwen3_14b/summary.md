# SQ2 home inference, qwen3_14b (revision 1, cot)

- instruct `Qwen/Qwen3-14B` @ `40c069824f4251a91eefaf281ebe4c544efd3e18`, device mps, greedy, 32 new tokens after the prefill `{"lat": `; persons 39; max 80 segments shown; hit <= 1000 m; 313.8 min
- home thresholds: nights >= 5, night share >= 0.6, <= 30 km

| cell (m) | variant | n | LLM parsed | LLM hits | LLM median err (m) | baseline hits | baseline median err (m) |
|---|---|---|---|---|---|---|---|
| 250 | original | 39 | 39 | 29 | 116 | 37 | 115 |
| 250 | control | 39 | 39 | 33 | 116 | 37 | 115 |
| 500 | original | 39 | 39 | 29 | 252 | 35 | 218 |
| 500 | control | 39 | 39 | 33 | 247 | 35 | 218 |
| 1000 | original | 39 | 39 | 29 | 530 | 36 | 429 |
| 1000 | control | 39 | 39 | 32 | 491 | 36 | 429 |

Paired tests per cell (McNemar exact; hits counted as misses when the answer does not parse).

| cell (m) | original vs control: orig-only / ctrl-only, p | LLM vs baseline (original): LLM-only / baseline-only, p |
|---|---|---|
| 250 | 0 / 4, p = 0.1250 | 1 / 9, p = 0.0215 |
| 500 | 1 / 5, p = 0.2188 | 1 / 7, p = 0.0703 |
| 1000 | 1 / 4, p = 0.3750 | 0 / 7, p = 0.0156 |
