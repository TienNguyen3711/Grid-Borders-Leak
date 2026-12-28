# SQ3 extension, arm attacks

## 20261228_sq3c_attacks

Ceiling of eps_LB at the Bonferroni level: 5.34. 'limited by N': within 0.05 of it, so the value shows what the runs can certify, not how much the output leaks.

| mechanism | pair | border | eps | TP | FN | FP | TN | eps_LB 95% | eps_LB Bonferroni | note |
|---|---|---|---|---|---|---|---|---|---|---|
| AdaTrace | N2 | released | 0.5 | 942 | 58 | 0 | 1000 | 5.53 | 5.26 | above claimed eps |
| AdaTrace | N2 | released | 1.0 | 879 | 121 | 0 | 1000 | 5.45 | 5.18 | above claimed eps |
| AdaTrace | N2 | released | 2.0 | 833 | 167 | 0 | 1000 | 5.39 | 5.12 | above claimed eps |
