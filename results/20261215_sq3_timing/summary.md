# SQ3 timing, 2026-12-15

Provisional D: 20 GeoLife persons (seed 3), 1506 trajectories, 116279 points after thinning to one point per 60 s; eps = 1.0; 5 timed runs after one warm-up. AdaTrace: one JVM for all runs (mean per run).

4000 runs = N = 1000 threshold + 1000 main runs on each of the two inputs (one setting).

| mechanism | mode | s/run (median) | s/run (max) | output trajectories | h for 4000 runs, 1 core |
|---|---|---|---|---|---|
| LDPTrace | released | 0.24 | 0.29 | [1506] | 0.27 |
| LDPTrace | public border | 0.22 | 0.24 | [1506] | 0.25 |
| PrivTrace | released | 5.41 | 5.92 | [1506] | 6.01 |
| PrivTrace | public border | 5.82 | 6.1 | [1506] | 6.47 |
| AdaTrace | released | 0.13 | 0.13 | [1506] | 0.14 |
| AdaTrace | public border | 0.13 | 0.13 | [1506] | 0.15 |
