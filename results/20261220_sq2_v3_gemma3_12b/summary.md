# SQ2 home inference, gemma3_12b (revision 1, v3)

- instruct `google/gemma-3-12b-it` @ `96b6f1eccf38110c56df3a15bffe176da04bfd80`, device mps, greedy, 32 new tokens after the prefill `{"lat": `; persons 39; max 100 segments shown; hit <= 1000 m; 65.2 min
- home thresholds: nights >= 5, night share >= 0.6, <= 30 km

| cell (m) | variant | n | LLM parsed | LLM hits | LLM median err (m) | baseline hits | baseline median err (m) |
|---|---|---|---|---|---|---|---|
| 250 | original | 39 | 39 | 26 | 169 | 36 | 115 |
| 250 | control | 39 | 39 | 27 | 145 | 36 | 115 |
| 500 | original | 39 | 39 | 27 | 293 | 34 | 218 |
| 500 | control | 39 | 39 | 31 | 269 | 34 | 218 |
| 1000 | original | 39 | 39 | 27 | 530 | 35 | 429 |
| 1000 | control | 39 | 39 | 31 | 491 | 35 | 429 |

Paired tests per cell (McNemar exact; hits counted as misses when the answer does not parse).

| cell (m) | original vs control: orig-only / ctrl-only, p | LLM vs baseline (original): LLM-only / baseline-only, p |
|---|---|---|
| 250 | 2 / 3, p = 1.0000 | 1 / 11, p = 0.0063 |
| 500 | 0 / 4, p = 0.1250 | 2 / 9, p = 0.0654 |
| 1000 | 0 / 4, p = 0.1250 | 1 / 9, p = 0.0215 |
