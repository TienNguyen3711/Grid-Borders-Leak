# SQ2 home inference, llama31_8b (revision 1, v3)

- instruct `meta-llama/Llama-3.1-8B-Instruct` @ `0e9e39f249a16976918f6564b8830bc894c89659`, device mps, greedy, 32 new tokens after the prefill `{"lat": `; persons 39; max 100 segments shown; hit <= 1000 m; 26.1 min
- home thresholds: nights >= 5, night share >= 0.6, <= 30 km

| cell (m) | variant | n | LLM parsed | LLM hits | LLM median err (m) | baseline hits | baseline median err (m) |
|---|---|---|---|---|---|---|---|
| 250 | original | 39 | 39 | 24 | 175 | 36 | 115 |
| 250 | control | 39 | 39 | 23 | 178 | 36 | 115 |
| 500 | original | 39 | 39 | 27 | 288 | 34 | 218 |
| 500 | control | 39 | 39 | 24 | 344 | 34 | 218 |
| 1000 | original | 39 | 39 | 26 | 562 | 35 | 429 |
| 1000 | control | 39 | 39 | 23 | 646 | 35 | 429 |

Paired tests per cell (McNemar exact; hits counted as misses when the answer does not parse).

| cell (m) | original vs control: orig-only / ctrl-only, p | LLM vs baseline (original): LLM-only / baseline-only, p |
|---|---|---|
| 250 | 3 / 2, p = 1.0000 | 1 / 13, p = 0.0018 |
| 500 | 3 / 0, p = 0.2500 | 2 / 9, p = 0.0654 |
| 1000 | 3 / 0, p = 0.2500 | 1 / 10, p = 0.0117 |
