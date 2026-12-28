# SQ1: blind baseline (no language model; post hoc)

Hashed character 1-4-grams, L2 logistic regression on pair differences, 5-fold CV averaged over 5 fold splits, p from 999 label swaps inside pairs. The confirmatory snippets were rebuilt and equal the stored line 16 of every variant.

| dataset | texts | pairs | AUC | 95% CI (bootstrap) | original scored higher | p (permutation) |
|---|---|---|---|---|---|---|
| geolife | current control (k x 0.0001 deg) | 500 | 0.527 | [0.479, 0.576] | 254 / 500 | 0.248 |
| geolife | same, coordinates cut at the 4th decimal | 500 | 0.577 | [0.528, 0.629] | 285 / 500 | 0.014 |
| geolife | placebo: control vs control2 | 500 | 0.508 | [0.463, 0.559] | 259 / 500 | 0.412 |
| geolife | third-decimal control (k x 0.001 deg) | 500 | 0.718 | [0.674, 0.762] | 324 / 500 | 0.001 |
| geolife | rotation (rejected) | 500 | 0.999 | [0.997, 1.000] | 489 / 500 | 0.001 |
| tdrive | current control (k x 0.0001 deg) | 500 | 0.573 | [0.521, 0.622] | 279 / 500 | 0.025 |
| tdrive | same, coordinates cut at the 4th decimal | 500 | 0.562 | [0.512, 0.612] | 267 / 500 | 0.036 |
| tdrive | placebo: control vs control2 | 500 | 0.472 | [0.422, 0.523] | 241 / 500 | 0.766 |
| tdrive | third-decimal control (k x 0.001 deg) | 500 | 0.730 | [0.686, 0.775] | 342 / 500 | 0.001 |
| tdrive | rotation (rejected) | 500 | 0.990 | [0.985, 0.995] | 459 / 500 | 0.001 |
| tdrive | first translation, trailing zeros (rejected) | 500 | 0.675 | [0.628, 0.721] | 318 / 500 | 0.001 |

Where the signal can come from: distinct 0.001-degree cells of the first line (originals share popular places, a translation blurs them) and snippets with a coordinate ending in 0.

| dataset | texts | distinct cells (of 500) | snippets with a trailing zero |
|---|---|---|---|
| geolife | original | 442 | 0 |
| geolife | control | 467 | 0 |
| geolife | control2 | 462 | 0 |
| geolife | control3 | 491 | 0 |
| tdrive | original | 486 | 2 |
| tdrive | control | 496 | 0 |
| tdrive | control2 | 497 | 0 |
| tdrive | control3 | 498 | 0 |
