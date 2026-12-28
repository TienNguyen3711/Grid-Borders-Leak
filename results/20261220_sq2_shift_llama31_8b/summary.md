# SQ2 home inference, llama31_8b (revision 1, shift)

- instruct `meta-llama/Llama-3.1-8B-Instruct` @ `0e9e39f249a16976918f6564b8830bc894c89659`, device mps, greedy, 32 new tokens after the prefill `{"lat": `; persons 39; max 100 segments shown; hit <= 1000 m; 26.5 min
- home thresholds: nights >= 5, night share >= 0.6, <= 30 km

| cell (m) | variant | n | LLM parsed | LLM hits | LLM median err (m) | baseline hits | baseline median err (m) |
|---|---|---|---|---|---|---|---|
| 250 | original | 39 | 39 | 22 | 178 | 36 | 115 |
| 250 | control | 39 | 39 | 24 | 178 | 36 | 115 |
| 500 | original | 39 | 39 | 24 | 313 | 34 | 218 |
| 500 | control | 39 | 39 | 25 | 293 | 34 | 218 |
| 1000 | original | 39 | 39 | 24 | 623 | 35 | 429 |
| 1000 | control | 39 | 39 | 23 | 623 | 35 | 429 |

Paired tests per cell (McNemar exact; hits counted as misses when the answer does not parse).

| cell (m) | original vs control: orig-only / ctrl-only, p | LLM vs baseline (original): LLM-only / baseline-only, p |
|---|---|---|
| 250 | 3 / 5, p = 0.7266 | 1 / 15, p = 0.0005 |
| 500 | 0 / 1, p = 1.0000 | 2 / 12, p = 0.0129 |
| 1000 | 3 / 2, p = 1.0000 | 1 / 12, p = 0.0034 |
