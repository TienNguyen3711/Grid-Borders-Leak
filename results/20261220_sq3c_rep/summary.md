# SQ3 extension, arm rep

## 20261220_sq3c_rep

Ceiling of eps_LB at the Bonferroni level: 5.02. 'limited by N': within 0.05 of it, so the value shows what the runs can certify, not how much the output leaks.

| mechanism | pair | border | eps | TP | FN | FP | TN | eps_LB 95% | eps_LB Bonferroni | note |
|---|---|---|---|---|---|---|---|---|---|---|
| LDPTrace | N2 | released | 0.5 | 995 | 5 | 0 | 1000 | 5.59 | 5.01 | above claimed eps; limited by N |
| LDPTrace | N2 | released | 1.0 | 992 | 8 | 0 | 1000 | 5.59 | 5.01 | above claimed eps; limited by N |
| LDPTrace | N2 | released | 1.5 | 993 | 7 | 0 | 1000 | 5.59 | 5.01 | above claimed eps; limited by N |
| LDPTrace | N2 | public | 0.5 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| LDPTrace | N2 | public | 1.0 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| LDPTrace | N2 | public | 1.5 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| AdaTrace | N2 | released | 0.5 | 1000 | 0 | 0 | 1000 | 5.60 | 5.02 | above claimed eps; limited by N |
| AdaTrace | N2 | released | 1.0 | 1000 | 0 | 0 | 1000 | 5.60 | 5.02 | above claimed eps; limited by N |
| AdaTrace | N2 | released | 2.0 | 1000 | 0 | 0 | 1000 | 5.60 | 5.02 | above claimed eps; limited by N |
| AdaTrace | N2 | public | 0.5 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| AdaTrace | N2 | public | 1.0 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| AdaTrace | N2 | public | 2.0 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| PrivTrace | N2 | released | 0.5 | 142 | 858 | 0 | 1000 | 3.49 | 2.83 | above claimed eps |
| PrivTrace | N2 | released | 1.0 | 148 | 852 | 0 | 1000 | 3.54 | 2.87 | above claimed eps |
| PrivTrace | N2 | released | 2.0 | 208 | 792 | 0 | 1000 | 3.91 | 3.26 | above claimed eps |
| PrivTrace | N2 | public | 0.5 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| PrivTrace | N2 | public | 1.0 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| PrivTrace | N2 | public | 2.0 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
