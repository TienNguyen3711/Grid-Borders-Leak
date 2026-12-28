# SQ2 home inference, gemma3_12b (revision 1, v1)

- instruct `google/gemma-3-12b-it` @ `96b6f1eccf38110c56df3a15bffe176da04bfd80`, device mps, greedy, 32 new tokens after the prefill `{"lat": `; persons 39; max 100 segments shown; hit <= 1000 m; 64.3 min
- home thresholds: nights >= 5, night share >= 0.6, <= 30 km

| cell (m) | variant | n | LLM parsed | LLM hits | LLM median err (m) | baseline hits | baseline median err (m) |
|---|---|---|---|---|---|---|---|
| 250 | original | 39 | 39 | 21 | 405 | 36 | 115 |
| 250 | control | 39 | 39 | 20 | 606 | 36 | 115 |
| 500 | original | 39 | 39 | 22 | 422 | 34 | 218 |
| 500 | control | 39 | 39 | 25 | 344 | 34 | 218 |
| 1000 | original | 39 | 39 | 23 | 647 | 35 | 429 |
| 1000 | control | 39 | 39 | 27 | 562 | 35 | 429 |

Paired tests per cell (McNemar exact; hits counted as misses when the answer does not parse).

| cell (m) | original vs control: orig-only / ctrl-only, p | LLM vs baseline (original): LLM-only / baseline-only, p |
|---|---|---|
| 250 | 3 / 2, p = 1.0000 | 1 / 16, p = 0.0003 |
| 500 | 2 / 5, p = 0.4531 | 2 / 14, p = 0.0042 |
| 1000 | 1 / 5, p = 0.2188 | 1 / 13, p = 0.0018 |
