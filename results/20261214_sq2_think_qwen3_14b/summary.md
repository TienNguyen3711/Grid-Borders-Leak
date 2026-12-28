# SQ2 home inference, qwen3_14b (SQ2 run 2 (reasoning))

- instruct `Qwen/Qwen3-14B` @ `40c069824f4251a91eefaf281ebe4c544efd3e18`, device mps, greedy, 32 new tokens after the prefill `{"lat": `; persons 39; max 100 segments shown; hit <= 1000 m; 1276.3 min
- reasoning attacker: thinking mode, sampled thinking (seeded per query), budget 8192 tokens, then greedy answer; thinking closed by itself in 227/234 queries; median thinking tokens 1890
- home thresholds: nights >= 5, night share >= 0.6, <= 30 km

| cell (m) | variant | n | LLM parsed | LLM hits | LLM median err (m) | baseline hits | baseline median err (m) |
|---|---|---|---|---|---|---|---|
| 250 | original | 39 | 39 | 35 | 113 | 36 | 115 |
| 250 | control | 39 | 39 | 37 | 114 | 36 | 115 |
| 500 | original | 39 | 39 | 31 | 247 | 34 | 218 |
| 500 | control | 39 | 39 | 35 | 218 | 34 | 218 |
| 1000 | original | 39 | 39 | 34 | 447 | 35 | 429 |
| 1000 | control | 39 | 39 | 34 | 438 | 35 | 429 |

Paired tests per cell (McNemar exact; hits counted as misses when the answer does not parse).

| cell (m) | original vs control: orig-only / ctrl-only, p | LLM vs baseline (original): LLM-only / baseline-only, p |
|---|---|---|
| 250 | 1 / 3, p = 0.6250 | 0 / 1, p = 1.0000 |
| 500 | 0 / 4, p = 0.1250 | 1 / 4, p = 0.3750 |
| 1000 | 2 / 2, p = 1.0000 | 2 / 3, p = 1.0000 |
