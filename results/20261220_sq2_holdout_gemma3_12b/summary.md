# SQ2 home inference, gemma3_12b (revision 1, holdout)

- instruct `google/gemma-3-12b-it` @ `96b6f1eccf38110c56df3a15bffe176da04bfd80`, device mps, greedy, 32 new tokens after the prefill `{"lat": `; persons 31; max 100 segments shown; hit <= 1000 m; 47.9 min
- home thresholds: nights >= 5, night share >= 0.6, <= 30 km

| cell (m) | variant | n | LLM parsed | LLM hits | LLM median err (m) | baseline hits | baseline median err (m) |
|---|---|---|---|---|---|---|---|
| 250 | original | 31 | 31 | 18 | 391 | 23 | 139 |
| 250 | control | 31 | 31 | 17 | 453 | 23 | 139 |
| 500 | original | 31 | 31 | 16 | 517 | 21 | 290 |
| 500 | control | 31 | 31 | 16 | 534 | 21 | 290 |
| 1000 | original | 31 | 31 | 15 | 1145 | 20 | 558 |
| 1000 | control | 31 | 31 | 21 | 668 | 20 | 558 |

Paired tests per cell (McNemar exact; hits counted as misses when the answer does not parse).

| cell (m) | original vs control: orig-only / ctrl-only, p | LLM vs baseline (original): LLM-only / baseline-only, p |
|---|---|---|
| 250 | 2 / 1, p = 1.0000 | 3 / 8, p = 0.2266 |
| 500 | 2 / 2, p = 1.0000 | 3 / 8, p = 0.2266 |
| 1000 | 0 / 6, p = 0.0312 | 4 / 9, p = 0.2668 |
