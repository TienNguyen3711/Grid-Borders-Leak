# SQ3 self-check: Laplace counting query, D vs D + one record, score = output

500 independent audits per row (threshold runs = main runs = N, separate seeds).

| N | eps claimed | mechanism | true eps | median eps_LB | max eps_LB | share eps_LB > claim | share eps_LB > true |
|---|---|---|---|---|---|---|---|
| 500 | 0.5 | correct | 0.5 | 0.265 | 0.386 | 0.000 | 0.000 |
| 500 | 0.5 | bug_2eps | 1.0 | 0.699 | 0.903 | 0.908 | 0.000 |
| 500 | 1.0 | correct | 1.0 | 0.699 | 0.903 | 0.000 | 0.000 |
| 500 | 1.0 | bug_2eps | 2.0 | 1.535 | 2.058 | 0.964 | 0.002 |
| 500 | 2.0 | correct | 2.0 | 1.535 | 2.058 | 0.002 | 0.002 |
| 500 | 2.0 | bug_2eps | 4.0 | 3.055 | 4.23 | 1.000 | 0.006 |
| 500 | 4.0 | correct | 4.0 | 3.055 | 4.23 | 0.006 | 0.006 |
| 500 | 4.0 | bug_2eps | 8.0 | 4.436 | 4.887 | 0.880 | 0.000 |
| 1000 | 0.5 | correct | 0.5 | 0.327 | 0.484 | 0.000 | 0.000 |
| 1000 | 0.5 | bug_2eps | 1.0 | 0.781 | 0.969 | 0.972 | 0.000 |
| 1000 | 1.0 | correct | 1.0 | 0.781 | 0.969 | 0.000 | 0.000 |
| 1000 | 1.0 | bug_2eps | 2.0 | 1.664 | 2.056 | 0.980 | 0.004 |
| 1000 | 2.0 | correct | 2.0 | 1.664 | 2.056 | 0.004 | 0.004 |
| 1000 | 2.0 | bug_2eps | 4.0 | 3.293 | 4.383 | 1.000 | 0.012 |
| 1000 | 4.0 | correct | 4.0 | 3.293 | 4.383 | 0.012 | 0.012 |
| 1000 | 4.0 | bug_2eps | 8.0 | 5.081 | 5.578 | 1.000 | 0.000 |

Pass criteria: correct -> share eps_LB > true eps <= 0.05 (the 95% guarantee); bug -> share eps_LB > claim high (detection power).
