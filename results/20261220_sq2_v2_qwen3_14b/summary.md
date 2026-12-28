# SQ2 home inference, qwen3_14b (revision 1, v2)

- instruct `Qwen/Qwen3-14B` @ `40c069824f4251a91eefaf281ebe4c544efd3e18`, device mps, greedy, 32 new tokens after the prefill `{"lat": `; persons 39; max 100 segments shown; hit <= 1000 m; 60.0 min
- home thresholds: nights >= 5, night share >= 0.6, <= 30 km

| cell (m) | variant | n | LLM parsed | LLM hits | LLM median err (m) | baseline hits | baseline median err (m) |
|---|---|---|---|---|---|---|---|
| 250 | original | 39 | 39 | 22 | 192 | 36 | 115 |
| 250 | control | 39 | 39 | 26 | 169 | 36 | 115 |
| 500 | original | 39 | 39 | 24 | 344 | 34 | 218 |
| 500 | control | 39 | 39 | 26 | 292 | 34 | 218 |
| 1000 | original | 39 | 39 | 28 | 491 | 35 | 429 |
| 1000 | control | 39 | 39 | 28 | 487 | 35 | 429 |

Paired tests per cell (McNemar exact; hits counted as misses when the answer does not parse).

| cell (m) | original vs control: orig-only / ctrl-only, p | LLM vs baseline (original): LLM-only / baseline-only, p |
|---|---|---|
| 250 | 1 / 5, p = 0.2188 | 0 / 14, p = 0.0001 |
| 500 | 0 / 2, p = 0.5000 | 2 / 12, p = 0.0129 |
| 1000 | 2 / 2, p = 1.0000 | 1 / 8, p = 0.0391 |
