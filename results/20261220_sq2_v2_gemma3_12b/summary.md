# SQ2 home inference, gemma3_12b (revision 1, v2)

- instruct `google/gemma-3-12b-it` @ `96b6f1eccf38110c56df3a15bffe176da04bfd80`, device mps, greedy, 32 new tokens after the prefill `{"lat": `; persons 39; max 100 segments shown; hit <= 1000 m; 63.5 min
- home thresholds: nights >= 5, night share >= 0.6, <= 30 km

| cell (m) | variant | n | LLM parsed | LLM hits | LLM median err (m) | baseline hits | baseline median err (m) |
|---|---|---|---|---|---|---|---|
| 250 | original | 39 | 39 | 16 | 1903 | 36 | 115 |
| 250 | control | 39 | 39 | 18 | 1228 | 36 | 115 |
| 500 | original | 39 | 39 | 15 | 1809 | 34 | 218 |
| 500 | control | 39 | 39 | 17 | 1403 | 34 | 218 |
| 1000 | original | 39 | 39 | 17 | 1163 | 35 | 429 |
| 1000 | control | 39 | 39 | 24 | 842 | 35 | 429 |

Paired tests per cell (McNemar exact; hits counted as misses when the answer does not parse).

| cell (m) | original vs control: orig-only / ctrl-only, p | LLM vs baseline (original): LLM-only / baseline-only, p |
|---|---|---|
| 250 | 5 / 7, p = 0.7744 | 2 / 22, p = 0.0000 |
| 500 | 3 / 5, p = 0.7266 | 0 / 19, p = 0.0000 |
| 1000 | 1 / 8, p = 0.0391 | 0 / 18, p = 0.0000 |
