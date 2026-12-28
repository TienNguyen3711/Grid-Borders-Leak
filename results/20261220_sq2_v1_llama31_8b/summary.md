# SQ2 home inference, llama31_8b (revision 1, v1)

- instruct `meta-llama/Llama-3.1-8B-Instruct` @ `0e9e39f249a16976918f6564b8830bc894c89659`, device mps, greedy, 32 new tokens after the prefill `{"lat": `; persons 39; max 100 segments shown; hit <= 1000 m; 25.9 min
- home thresholds: nights >= 5, night share >= 0.6, <= 30 km

| cell (m) | variant | n | LLM parsed | LLM hits | LLM median err (m) | baseline hits | baseline median err (m) |
|---|---|---|---|---|---|---|---|
| 250 | original | 39 | 39 | 18 | 1903 | 36 | 115 |
| 250 | control | 39 | 39 | 23 | 178 | 36 | 115 |
| 500 | original | 39 | 39 | 21 | 425 | 34 | 218 |
| 500 | control | 39 | 39 | 23 | 350 | 34 | 218 |
| 1000 | original | 39 | 39 | 18 | 1657 | 35 | 429 |
| 1000 | control | 39 | 39 | 25 | 573 | 35 | 429 |

Paired tests per cell (McNemar exact; hits counted as misses when the answer does not parse).

| cell (m) | original vs control: orig-only / ctrl-only, p | LLM vs baseline (original): LLM-only / baseline-only, p |
|---|---|---|
| 250 | 2 / 7, p = 0.1797 | 1 / 19, p = 0.0000 |
| 500 | 2 / 4, p = 0.6875 | 1 / 14, p = 0.0010 |
| 1000 | 1 / 8, p = 0.0391 | 1 / 18, p = 0.0001 |
