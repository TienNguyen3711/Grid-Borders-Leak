# SQ2 home inference, llama31_8b (revision 1, holdout)

- instruct `meta-llama/Llama-3.1-8B-Instruct` @ `0e9e39f249a16976918f6564b8830bc894c89659`, device mps, greedy, 32 new tokens after the prefill `{"lat": `; persons 31; max 100 segments shown; hit <= 1000 m; 21.1 min
- home thresholds: nights >= 5, night share >= 0.6, <= 30 km

| cell (m) | variant | n | LLM parsed | LLM hits | LLM median err (m) | baseline hits | baseline median err (m) |
|---|---|---|---|---|---|---|---|
| 250 | original | 31 | 31 | 16 | 439 | 23 | 139 |
| 250 | control | 31 | 31 | 18 | 247 | 23 | 139 |
| 500 | original | 31 | 31 | 15 | 1311 | 21 | 290 |
| 500 | control | 31 | 31 | 18 | 425 | 21 | 290 |
| 1000 | original | 31 | 31 | 15 | 1445 | 20 | 558 |
| 1000 | control | 31 | 31 | 15 | 1746 | 20 | 558 |

Paired tests per cell (McNemar exact; hits counted as misses when the answer does not parse).

| cell (m) | original vs control: orig-only / ctrl-only, p | LLM vs baseline (original): LLM-only / baseline-only, p |
|---|---|---|
| 250 | 1 / 3, p = 0.6250 | 3 / 10, p = 0.0923 |
| 500 | 1 / 4, p = 0.3750 | 3 / 9, p = 0.1460 |
| 1000 | 3 / 3, p = 1.0000 | 5 / 10, p = 0.3018 |
