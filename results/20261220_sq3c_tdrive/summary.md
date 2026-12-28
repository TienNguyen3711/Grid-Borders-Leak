# SQ3 extension, arm tdrive (1500 taxis)

LDPTrace and AdaTrace only. The PrivTrace settings were cancelled before any score was seen and moved to arm tdrive600 (PLAN.md 4b, 2026-12-21). Bonferroni level of all 18 T-Drive settings.

## 20261220_sq3c_tdrive

Ceiling of eps_LB at the Bonferroni level: 5.02. 'limited by N': within 0.05 of it, so the value shows what the runs can certify, not how much the output leaks.

| mechanism | pair | border | eps | TP | FN | FP | TN | eps_LB 95% | eps_LB Bonferroni | note |
|---|---|---|---|---|---|---|---|---|---|---|
| LDPTrace | N2 | released | 0.5 | 996 | 4 | 0 | 1000 | 5.59 | 5.01 | above claimed eps; limited by N |
| LDPTrace | N2 | released | 1.0 | 995 | 5 | 0 | 1000 | 5.59 | 5.01 | above claimed eps; limited by N |
| LDPTrace | N2 | released | 1.5 | 994 | 6 | 0 | 1000 | 5.59 | 5.01 | above claimed eps; limited by N |
| LDPTrace | N2 | public | 0.5 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| LDPTrace | N2 | public | 1.0 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| LDPTrace | N2 | public | 1.5 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| AdaTrace | N2 | released | 0.5 | 1000 | 0 | 0 | 1000 | 5.60 | 5.02 | above claimed eps; limited by N |
| AdaTrace | N2 | released | 1.0 | 1000 | 0 | 0 | 1000 | 5.60 | 5.02 | above claimed eps; limited by N |
| AdaTrace | N2 | released | 2.0 | 1000 | 0 | 0 | 1000 | 5.60 | 5.02 | above claimed eps; limited by N |
| AdaTrace | N2 | public | 0.5 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| AdaTrace | N2 | public | 1.0 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| AdaTrace | N2 | public | 2.0 | 935 | 65 | 932 | 68 | 0.00 | 0.00 |  |
