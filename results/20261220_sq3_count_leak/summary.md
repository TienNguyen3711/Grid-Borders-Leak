# SQ3: output count and PrivTrace grid size

Code as released (output size not fixed), eps = 1, 20 runs per mechanism and input.

| input | trajectories in | LDPTrace out | AdaTrace out | PrivTrace out |
|---|---|---|---|---|
| D | 1506 | 1506 | 1506 | 1506 |
| D + canary | 1507 | 1507 | 1507 | 1507 |

PrivTrace first-level grid size K (from the exact point count, not fixed in any audit):

| input | points | K |
|---|---|---|
| D | 116279 | 13 |
| D + canary (audit 1) | 116318 | 13 |
| D - person (audit 1) | 114145 | 13 |
| D + margin canary (audit 2, N1) | 116318 | 13 |
| D - outlier (audit 2, N2) | 115977 | 13 |
