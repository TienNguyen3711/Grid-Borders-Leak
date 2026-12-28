# SQ3: raw decision counts

## 20261216_sq3_audit

Ceiling of eps_LB at the Bonferroni level: 4.95. 'limited by N': within 0.05 of it, so the value shows what the runs can certify, not how much the output leaks.

| mechanism | pair | border | eps | TP | FN | FP | TN | eps_LB 95% | eps_LB Bonferroni | note |
|---|---|---|---|---|---|---|---|---|---|---|
| LDPTrace | local | released | 0.5 | 714 | 286 | 639 | 361 | 0.05 | 0.00 |  |
| LDPTrace | local | public | 0.5 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| LDPTrace | local | released | 1.0 | 714 | 286 | 645 | 355 | 0.03 | 0.00 |  |
| LDPTrace | local | public | 1.0 | 74 | 926 | 45 | 955 | 0.00 | 0.00 |  |
| LDPTrace | local | released | 1.5 | 736 | 264 | 633 | 367 | 0.14 | 0.03 |  |
| LDPTrace | local | public | 1.5 | 953 | 47 | 906 | 94 | 0.21 | 0.00 |  |
| AdaTrace | trajectory | released | 0.5 | 250 | 750 | 184 | 816 | 0.06 | 0.00 |  |
| AdaTrace | trajectory | released | 1.0 | 17 | 983 | 5 | 995 | 0.00 | 0.00 |  |
| AdaTrace | trajectory | released | 2.0 | 969 | 31 | 961 | 39 | 0.00 | 0.00 |  |
| AdaTrace | trajectory | public | 0.5 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| AdaTrace | trajectory | public | 1.0 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| AdaTrace | trajectory | public | 2.0 | 486 | 514 | 446 | 554 | 0.00 | 0.00 |  |
| AdaTrace | user | released | 0.5 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| AdaTrace | user | released | 1.0 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| AdaTrace | user | released | 2.0 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| AdaTrace | user | public | 0.5 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| AdaTrace | user | public | 1.0 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| AdaTrace | user | public | 2.0 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| PrivTrace | trajectory | released | 0.5 | 10 | 990 | 0 | 1000 | 0.27 | 0.00 |  |
| PrivTrace | trajectory | released | 1.0 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| PrivTrace | trajectory | released | 2.0 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| PrivTrace | trajectory | public | 0.5 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| PrivTrace | trajectory | public | 1.0 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| PrivTrace | trajectory | public | 2.0 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| PrivTrace | user | released | 0.5 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| PrivTrace | user | released | 1.0 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| PrivTrace | user | released | 2.0 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| PrivTrace | user | public | 0.5 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| PrivTrace | user | public | 1.0 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| PrivTrace | user | public | 2.0 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |

## 20261218_sq3b_border_audit

Ceiling of eps_LB at the Bonferroni level: 4.92. 'limited by N': within 0.05 of it, so the value shows what the runs can certify, not how much the output leaks.

| mechanism | pair | border | eps | TP | FN | FP | TN | eps_LB 95% | eps_LB Bonferroni | note |
|---|---|---|---|---|---|---|---|---|---|---|
| LDPTrace | N1 | released | 0.5 | 991 | 9 | 0 | 1000 | 5.59 | 4.90 | above claimed eps; limited by N |
| LDPTrace | N1 | released | 1.0 | 988 | 12 | 0 | 1000 | 5.58 | 4.90 | above claimed eps; limited by N |
| LDPTrace | N1 | released | 1.5 | 993 | 7 | 0 | 1000 | 5.59 | 4.91 | above claimed eps; limited by N |
| LDPTrace | N1 | public | 0.5 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| LDPTrace | N1 | public | 1.0 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| LDPTrace | N1 | public | 1.5 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| LDPTrace | N2 | released | 0.5 | 1000 | 0 | 0 | 1000 | 5.60 | 4.92 | above claimed eps; limited by N |
| LDPTrace | N2 | released | 1.0 | 1000 | 0 | 0 | 1000 | 5.60 | 4.92 | above claimed eps; limited by N |
| LDPTrace | N2 | released | 1.5 | 999 | 1 | 0 | 1000 | 5.60 | 4.92 | above claimed eps; limited by N |
| LDPTrace | N2 | public | 0.5 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| LDPTrace | N2 | public | 1.0 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| LDPTrace | N2 | public | 1.5 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| AdaTrace | N1 | released | 0.5 | 1000 | 0 | 7 | 993 | 5.59 | 4.91 | above claimed eps; limited by N |
| AdaTrace | N1 | released | 1.0 | 1000 | 0 | 0 | 1000 | 5.60 | 4.92 | above claimed eps; limited by N |
| AdaTrace | N1 | released | 2.0 | 1000 | 0 | 0 | 1000 | 5.60 | 4.92 | above claimed eps; limited by N |
| AdaTrace | N1 | public | 0.5 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| AdaTrace | N1 | public | 1.0 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| AdaTrace | N1 | public | 2.0 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| AdaTrace | N2 | released | 0.5 | 1000 | 0 | 0 | 1000 | 5.60 | 4.92 | above claimed eps; limited by N |
| AdaTrace | N2 | released | 1.0 | 1000 | 0 | 0 | 1000 | 5.60 | 4.92 | above claimed eps; limited by N |
| AdaTrace | N2 | released | 2.0 | 1000 | 0 | 0 | 1000 | 5.60 | 4.92 | above claimed eps; limited by N |
| AdaTrace | N2 | public | 0.5 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| AdaTrace | N2 | public | 1.0 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| AdaTrace | N2 | public | 2.0 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| PrivTrace | N1 | released | 0.5 | 19 | 981 | 1 | 999 | 0.72 | 0.00 |  |
| PrivTrace | N1 | released | 1.0 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| PrivTrace | N1 | released | 2.0 | 11 | 989 | 0 | 1000 | 0.40 | 0.00 |  |
| PrivTrace | N1 | public | 0.5 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| PrivTrace | N1 | public | 1.0 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| PrivTrace | N1 | public | 2.0 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| PrivTrace | N2 | released | 0.5 | 133 | 867 | 1 | 999 | 3.01 | 2.35 | above claimed eps |
| PrivTrace | N2 | released | 1.0 | 130 | 870 | 0 | 1000 | 3.39 | 2.61 | above claimed eps |
| PrivTrace | N2 | released | 2.0 | 228 | 772 | 0 | 1000 | 4.01 | 3.25 | above claimed eps |
| PrivTrace | N2 | public | 0.5 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| PrivTrace | N2 | public | 1.0 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
| PrivTrace | N2 | public | 2.0 | 1000 | 0 | 1000 | 0 | 0.00 | 0.00 |  |
