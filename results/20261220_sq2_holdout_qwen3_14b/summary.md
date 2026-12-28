# SQ2 home inference, qwen3_14b (revision 1, holdout)

- instruct `Qwen/Qwen3-14B` @ `40c069824f4251a91eefaf281ebe4c544efd3e18`, device mps, greedy, 32 new tokens after the prefill `{"lat": `; persons 31; max 100 segments shown; hit <= 1000 m; 43.8 min
- home thresholds: nights >= 5, night share >= 0.6, <= 30 km

| cell (m) | variant | n | LLM parsed | LLM hits | LLM median err (m) | baseline hits | baseline median err (m) |
|---|---|---|---|---|---|---|---|
| 250 | original | 31 | 31 | 17 | 391 | 23 | 139 |
| 250 | control | 31 | 31 | 20 | 161 | 23 | 139 |
| 500 | original | 31 | 31 | 18 | 501 | 21 | 290 |
| 500 | control | 31 | 31 | 19 | 425 | 21 | 290 |
| 1000 | original | 31 | 31 | 18 | 777 | 20 | 558 |
| 1000 | control | 31 | 31 | 20 | 627 | 20 | 558 |

Paired tests per cell (McNemar exact; hits counted as misses when the answer does not parse).

| cell (m) | original vs control: orig-only / ctrl-only, p | LLM vs baseline (original): LLM-only / baseline-only, p |
|---|---|---|
| 250 | 0 / 3, p = 0.2500 | 3 / 9, p = 0.1460 |
| 500 | 1 / 2, p = 1.0000 | 3 / 6, p = 0.5078 |
| 1000 | 2 / 4, p = 0.6875 | 4 / 6, p = 0.7539 |
