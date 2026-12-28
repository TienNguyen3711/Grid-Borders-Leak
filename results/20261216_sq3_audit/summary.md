# SQ3 audit

D: 20 persons, 1506 trajectories; N = 1000 threshold + 1000 main runs per input; output size fixed to 1506.
Canary cell [0, 5] (39 points); removed person g064 (k = 22 trajectories, cells [[1, 3]]).
Ceiling eps_LB 5.60 (95% per setting), 4.95 (Bonferroni over 30 settings).

| mechanism | border | level | eps | fp / N | fn / N | eps_LB (95%) | eps_LB (Bonferroni) | violation | min |
|---|---|---|---|---|---|---|---|---|---|
| LDPTrace | released | local | 0.5 | 639 / 1000 | 286 / 1000 | 0.050 | 0.000 | False | 0.0 |
| LDPTrace | public | local | 0.5 | 1000 / 1000 | 0 / 1000 | 0.000 | 0.000 | False | 0.0 |
| LDPTrace | released | local | 1.0 | 645 / 1000 | 286 / 1000 | 0.032 | 0.000 | False | 0.0 |
| LDPTrace | public | local | 1.0 | 45 / 1000 | 926 / 1000 | 0.000 | 0.000 | False | 0.0 |
| LDPTrace | released | local | 1.5 | 633 / 1000 | 264 / 1000 | 0.142 | 0.031 | False | 0.0 |
| LDPTrace | public | local | 1.5 | 906 / 1000 | 47 / 1000 | 0.212 | 0.000 | False | 0.0 |
| AdaTrace | released | trajectory | 0.5 | 184 / 1000 | 750 / 1000 | 0.065 | 0.000 | False | 1.6 |
| AdaTrace | released | trajectory | 1.0 | 5 / 1000 | 983 / 1000 | 0.000 | 0.000 | False | 1.7 |
| AdaTrace | released | trajectory | 2.0 | 961 / 1000 | 31 / 1000 | 0.000 | 0.000 | False | 1.7 |
| AdaTrace | public | trajectory | 0.5 | 1000 / 1000 | 0 / 1000 | 0.000 | 0.000 | False | 1.8 |
| AdaTrace | public | trajectory | 1.0 | 1000 / 1000 | 0 / 1000 | 0.000 | 0.000 | False | 1.7 |
| AdaTrace | public | trajectory | 2.0 | 446 / 1000 | 514 / 1000 | 0.000 | 0.000 | False | 1.7 |
| AdaTrace | released | user | 0.5 | 1000 / 1000 | 0 / 1000 | 0.000 | 0.000 | user-level > eps: False (k eps = 11) | 1.7 |
| AdaTrace | released | user | 1.0 | 1000 / 1000 | 0 / 1000 | 0.000 | 0.000 | user-level > eps: False (k eps = 22) | 1.7 |
| AdaTrace | released | user | 2.0 | 1000 / 1000 | 0 / 1000 | 0.000 | 0.000 | user-level > eps: False (k eps = 44) | 1.7 |
| AdaTrace | public | user | 0.5 | 1000 / 1000 | 0 / 1000 | 0.000 | 0.000 | user-level > eps: False (k eps = 11) | 1.9 |
| AdaTrace | public | user | 1.0 | 1000 / 1000 | 0 / 1000 | 0.000 | 0.000 | user-level > eps: False (k eps = 22) | 1.7 |
| AdaTrace | public | user | 2.0 | 1000 / 1000 | 0 / 1000 | 0.000 | 0.000 | user-level > eps: False (k eps = 44) | 1.7 |
| PrivTrace | released | trajectory | 0.5 | 0 / 1000 | 990 / 1000 | 0.266 | 0.000 | False | 66.4 |
| PrivTrace | released | trajectory | 1.0 | 1000 / 1000 | 0 / 1000 | 0.000 | 0.000 | False | 70.1 |
| PrivTrace | released | trajectory | 2.0 | 1000 / 1000 | 0 / 1000 | 0.000 | 0.000 | False | 73.6 |
| PrivTrace | public | trajectory | 0.5 | 1000 / 1000 | 0 / 1000 | 0.000 | 0.000 | False | 73.6 |
| PrivTrace | public | trajectory | 1.0 | 1000 / 1000 | 0 / 1000 | 0.000 | 0.000 | False | 79.1 |
| PrivTrace | public | trajectory | 2.0 | 1000 / 1000 | 0 / 1000 | 0.000 | 0.000 | False | 72.7 |
| PrivTrace | released | user | 0.5 | 1000 / 1000 | 0 / 1000 | 0.000 | 0.000 | user-level > eps: False (k eps = 11) | 67.9 |
| PrivTrace | released | user | 1.0 | 1000 / 1000 | 0 / 1000 | 0.000 | 0.000 | user-level > eps: False (k eps = 22) | 66.6 |
| PrivTrace | released | user | 2.0 | 1000 / 1000 | 0 / 1000 | 0.000 | 0.000 | user-level > eps: False (k eps = 44) | 107.8 |
| PrivTrace | public | user | 0.5 | 1000 / 1000 | 0 / 1000 | 0.000 | 0.000 | user-level > eps: False (k eps = 11) | 58.3 |
| PrivTrace | public | user | 1.0 | 1000 / 1000 | 0 / 1000 | 0.000 | 0.000 | user-level > eps: False (k eps = 22) | 58.3 |
| PrivTrace | public | user | 2.0 | 1000 / 1000 | 0 / 1000 | 0.000 | 0.000 | user-level > eps: False (k eps = 44) | 70.3 |
