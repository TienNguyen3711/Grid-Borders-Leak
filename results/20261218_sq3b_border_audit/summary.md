# SQ3 audit 2, border audit

D: 20 persons, 1506 trajectories; N = 1000 threshold + 1000 main runs per input; output size fixed to 1506.
N1: margin canary on the west side (39 points, outside bbox(D), inside the public box). N2: outlier trajectory 964 (g037, 302 points; bbox area after removal 0.799). LDPTrace t_in: trajectory 420 (g004).
Score: share of output points outside bbox(negative input). Ceiling eps_LB 5.60 (95%), 4.92 (Bonferroni over 36 settings).

| mechanism | neighbour | border | eps | fp / N | fn / N | score>0 neg / pos | eps_LB (95%) | eps_LB (Bonferroni) | violation | min |
|---|---|---|---|---|---|---|---|---|---|---|
| LDPTrace | N1 | released | 0.5 | 0 / 1000 | 9 / 1000 | 0.000 / 0.991 | 5.587 | 4.904 | True | 2.4 |
| LDPTrace | N1 | released | 1.0 | 0 / 1000 | 12 / 1000 | 0.000 / 0.988 | 5.583 | 4.899 | True | 2.6 |
| LDPTrace | N1 | released | 1.5 | 0 / 1000 | 7 / 1000 | 0.000 / 0.993 | 5.590 | 4.907 | True | 2.5 |
| LDPTrace | N1 | public | 0.5 | 1000 / 1000 | 0 / 1000 | 0.999 / 0.999 | 0.000 | 0.000 | False | 2.6 |
| LDPTrace | N1 | public | 1.0 | 1000 / 1000 | 0 / 1000 | 1.000 / 1.000 | 0.000 | 0.000 | False | 2.5 |
| LDPTrace | N1 | public | 1.5 | 1000 / 1000 | 0 / 1000 | 1.000 / 1.000 | 0.000 | 0.000 | False | 2.5 |
| LDPTrace | N2 | released | 0.5 | 0 / 1000 | 0 / 1000 | 0.001 / 1.000 | 5.601 | 4.920 | True | 2.5 |
| LDPTrace | N2 | released | 1.0 | 0 / 1000 | 0 / 1000 | 0.000 / 1.000 | 5.601 | 4.920 | True | 2.6 |
| LDPTrace | N2 | released | 1.5 | 0 / 1000 | 1 / 1000 | 0.000 / 1.000 | 5.599 | 4.918 | True | 2.5 |
| LDPTrace | N2 | public | 0.5 | 1000 / 1000 | 0 / 1000 | 1.000 / 1.000 | 0.000 | 0.000 | False | 2.5 |
| LDPTrace | N2 | public | 1.0 | 1000 / 1000 | 0 / 1000 | 1.000 / 1.000 | 0.000 | 0.000 | False | 2.4 |
| LDPTrace | N2 | public | 1.5 | 1000 / 1000 | 0 / 1000 | 1.000 / 1.000 | 0.000 | 0.000 | False | 2.4 |
| AdaTrace | N1 | released | 0.5 | 7 / 1000 | 0 / 1000 | 0.085 / 1.000 | 5.590 | 4.907 | True | 2.3 |
| AdaTrace | N1 | released | 1.0 | 0 / 1000 | 0 / 1000 | 0.053 / 1.000 | 5.601 | 4.920 | True | 2.1 |
| AdaTrace | N1 | released | 2.0 | 0 / 1000 | 0 / 1000 | 0.038 / 1.000 | 5.601 | 4.920 | True | 2.1 |
| AdaTrace | N1 | public | 0.5 | 1000 / 1000 | 0 / 1000 | 1.000 / 1.000 | 0.000 | 0.000 | False | 2.3 |
| AdaTrace | N1 | public | 1.0 | 1000 / 1000 | 0 / 1000 | 1.000 / 1.000 | 0.000 | 0.000 | False | 2.0 |
| AdaTrace | N1 | public | 2.0 | 1000 / 1000 | 0 / 1000 | 1.000 / 1.000 | 0.000 | 0.000 | False | 1.9 |
| AdaTrace | N2 | released | 0.5 | 0 / 1000 | 0 / 1000 | 0.102 / 1.000 | 5.601 | 4.920 | True | 2.3 |
| AdaTrace | N2 | released | 1.0 | 0 / 1000 | 0 / 1000 | 0.060 / 1.000 | 5.601 | 4.920 | True | 2.2 |
| AdaTrace | N2 | released | 2.0 | 0 / 1000 | 0 / 1000 | 0.032 / 1.000 | 5.601 | 4.920 | True | 2.0 |
| AdaTrace | N2 | public | 0.5 | 1000 / 1000 | 0 / 1000 | 1.000 / 1.000 | 0.000 | 0.000 | False | 2.3 |
| AdaTrace | N2 | public | 1.0 | 1000 / 1000 | 0 / 1000 | 1.000 / 1.000 | 0.000 | 0.000 | False | 2.2 |
| AdaTrace | N2 | public | 2.0 | 1000 / 1000 | 0 / 1000 | 1.000 / 1.000 | 0.000 | 0.000 | False | 2.1 |
| PrivTrace | N1 | released | 0.5 | 1 / 1000 | 981 / 1000 | 0.001 / 0.019 | 0.725 | 0.000 | False | 72.1 |
| PrivTrace | N1 | released | 1.0 | 1000 / 1000 | 0 / 1000 | 0.000 / 0.004 | 0.000 | 0.000 | False | 75.0 |
| PrivTrace | N1 | released | 2.0 | 0 / 1000 | 989 / 1000 | 0.000 / 0.011 | 0.402 | 0.000 | False | 78.7 |
| PrivTrace | N1 | public | 0.5 | 1000 / 1000 | 0 / 1000 | 0.022 / 0.022 | 0.000 | 0.000 | False | 65.3 |
| PrivTrace | N1 | public | 1.0 | 1000 / 1000 | 0 / 1000 | 0.017 / 0.017 | 0.000 | 0.000 | False | 59.6 |
| PrivTrace | N1 | public | 2.0 | 1000 / 1000 | 0 / 1000 | 0.018 / 0.023 | 0.000 | 0.000 | False | 56.6 |
| PrivTrace | N2 | released | 0.5 | 1 / 1000 | 867 / 1000 | 0.001 / 0.133 | 3.008 | 2.353 | True | 53.9 |
| PrivTrace | N2 | released | 1.0 | 0 / 1000 | 870 / 1000 | 0.000 / 0.130 | 3.395 | 2.607 | True | 53.3 |
| PrivTrace | N2 | released | 2.0 | 0 / 1000 | 772 / 1000 | 0.000 / 0.229 | 4.006 | 3.251 | True | 54.1 |
| PrivTrace | N2 | public | 0.5 | 1000 / 1000 | 0 / 1000 | 0.138 / 0.142 | 0.000 | 0.000 | False | 52.5 |
| PrivTrace | N2 | public | 1.0 | 1000 / 1000 | 0 / 1000 | 0.141 / 0.134 | 0.000 | 0.000 | False | 53.7 |
| PrivTrace | N2 | public | 2.0 | 1000 / 1000 | 0 / 1000 | 0.192 / 0.163 | 0.000 | 0.000 | False | 54.4 |
