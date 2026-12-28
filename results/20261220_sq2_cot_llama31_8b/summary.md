# SQ2 home inference, llama31_8b (revision 1, cot)

- instruct `meta-llama/Llama-3.1-8B-Instruct` @ `0e9e39f249a16976918f6564b8830bc894c89659`, device mps, greedy, 32 new tokens after the prefill `{"lat": `; persons 39; max 80 segments shown; hit <= 1000 m; 203.3 min
- home thresholds: nights >= 5, night share >= 0.6, <= 30 km

| cell (m) | variant | n | LLM parsed | LLM hits | LLM median err (m) | baseline hits | baseline median err (m) |
|---|---|---|---|---|---|---|---|
| 250 | original | 39 | 39 | 26 | 152 | 37 | 115 |
| 250 | control | 39 | 39 | 29 | 139 | 37 | 115 |
| 500 | original | 39 | 39 | 26 | 273 | 35 | 218 |
| 500 | control | 39 | 39 | 29 | 269 | 35 | 218 |
| 1000 | original | 39 | 39 | 21 | 705 | 36 | 429 |
| 1000 | control | 39 | 39 | 29 | 500 | 36 | 429 |

Paired tests per cell (McNemar exact; hits counted as misses when the answer does not parse).

| cell (m) | original vs control: orig-only / ctrl-only, p | LLM vs baseline (original): LLM-only / baseline-only, p |
|---|---|---|
| 250 | 0 / 3, p = 0.2500 | 1 / 12, p = 0.0034 |
| 500 | 3 / 6, p = 0.5078 | 0 / 9, p = 0.0039 |
| 1000 | 0 / 8, p = 0.0078 | 0 / 15, p = 0.0001 |
