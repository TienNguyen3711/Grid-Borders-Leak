# SQ2 home inference, gemma3_12b (SQ2 run 1)

- instruct `google/gemma-3-12b-it` @ `96b6f1eccf38110c56df3a15bffe176da04bfd80`, device mps, greedy, 32 new tokens after the prefill `{"lat": `; persons 39; max 100 segments shown; hit <= 1000 m; 52.6 min
- home thresholds: nights >= 5, night share >= 0.6, <= 30 km

| cell (m) | variant | n | LLM parsed | LLM hits | LLM median err (m) | baseline hits | baseline median err (m) |
|---|---|---|---|---|---|---|---|
| 250 | original | 39 | 39 | 25 | 173 | 36 | 115 |
| 250 | control | 39 | 39 | 21 | 226 | 36 | 115 |
| 500 | original | 39 | 39 | 23 | 351 | 34 | 218 |
| 500 | control | 39 | 39 | 27 | 292 | 34 | 218 |
| 1000 | original | 39 | 39 | 25 | 562 | 35 | 429 |
| 1000 | control | 39 | 39 | 30 | 500 | 35 | 429 |

Paired tests per cell (McNemar exact; hits counted as misses when the answer does not parse).

| cell (m) | original vs control: orig-only / ctrl-only, p | LLM vs baseline (original): LLM-only / baseline-only, p |
|---|---|---|
| 250 | 7 / 3, p = 0.3438 | 1 / 12, p = 0.0034 |
| 500 | 2 / 6, p = 0.2891 | 2 / 13, p = 0.0074 |
| 1000 | 0 / 5, p = 0.0625 | 1 / 11, p = 0.0063 |
