# SQ2 home inference, gemma3_12b (revision 1, cot)

- instruct `google/gemma-3-12b-it` @ `96b6f1eccf38110c56df3a15bffe176da04bfd80`, device mps, greedy, 32 new tokens after the prefill `{"lat": `; persons 39; max 80 segments shown; hit <= 1000 m; 323.6 min
- home thresholds: nights >= 5, night share >= 0.6, <= 30 km

| cell (m) | variant | n | LLM parsed | LLM hits | LLM median err (m) | baseline hits | baseline median err (m) |
|---|---|---|---|---|---|---|---|
| 250 | original | 39 | 39 | 28 | 115 | 37 | 115 |
| 250 | control | 39 | 39 | 28 | 145 | 37 | 115 |
| 500 | original | 39 | 39 | 31 | 250 | 35 | 218 |
| 500 | control | 39 | 39 | 30 | 269 | 35 | 218 |
| 1000 | original | 39 | 39 | 26 | 530 | 36 | 429 |
| 1000 | control | 39 | 39 | 29 | 484 | 36 | 429 |

Paired tests per cell (McNemar exact; hits counted as misses when the answer does not parse).

| cell (m) | original vs control: orig-only / ctrl-only, p | LLM vs baseline (original): LLM-only / baseline-only, p |
|---|---|---|
| 250 | 4 / 4, p = 1.0000 | 0 / 9, p = 0.0039 |
| 500 | 4 / 3, p = 1.0000 | 1 / 5, p = 0.2188 |
| 1000 | 2 / 5, p = 0.4531 | 0 / 10, p = 0.0020 |
