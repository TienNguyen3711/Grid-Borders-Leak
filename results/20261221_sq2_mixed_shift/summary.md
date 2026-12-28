# SQ2 pooled mixed-effects logistic model (whole-cell translation control, revision 1, post hoc)

- runs `results/20261220_sq2_shift_{m}`, 936 queries; reference levels: control, llama31_8b, 250 m
- planned model: hit ~ variant + model + cell + (1 | person); variant x model is exploratory

```
n 936 persons 39 hits 517 

== planned model, nAGQ = 1 (1 = Laplace) ==
convergence messages: none 
singular: FALSE 
                Estimate Std. Error z value Pr(>|z|)
(Intercept)       0.9455     0.6178  1.5304   0.1259
variantoriginal   0.2635     0.2019  1.3053   0.1918
modelolmo2_13b   -2.1951     0.3177 -6.9100   0.0000
modelgemma3_12b  -0.1944     0.2791 -0.6965   0.4861
modelqwen3_14b    0.3142     0.2809  1.1186   0.2633
cell500           0.2433     0.2470  0.9850   0.3246
cell1000          0.1521     0.2468  0.6163   0.5377
random intercept SD (person): 3.3059 
LRT variant: chisq 1.7106 df 1 p 0.1909 
OR original vs control (Wald): 1.3015 [ 0.8762 , 1.9333 ]
OR original vs control (profile 95%): 0.8771 1.9375 

== planned model, nAGQ = 25 (1 = Laplace) ==
convergence messages: none 
singular: FALSE 
                Estimate Std. Error z value Pr(>|z|)
(Intercept)       0.9454     0.6278  1.5059   0.1321
variantoriginal   0.2642     0.2022  1.3069   0.1912
modelolmo2_13b   -2.2033     0.3186 -6.9150   0.0000
modelgemma3_12b  -0.1948     0.2794 -0.6972   0.4857
modelqwen3_14b    0.3147     0.2812  1.1194   0.2630
cell500           0.2440     0.2474  0.9863   0.3240
cell1000          0.1525     0.2471  0.6171   0.5372
random intercept SD (person): 3.3918 
LRT variant: chisq 1.715 df 1 p 0.1903 
OR original vs control (Wald): 1.3024 [ 0.8763 , 1.9356 ]

== exploratory: variant x model (not planned) ==
LRT variant:model: chisq 4.6808 df 3 p 0.1967 
OR original vs control, llama31_8b : 0.855 [ 0.3935 , 1.8578 ] Wald p 0.6923 
OR original vs control, olmo2_13b : 2.0913 [ 0.892 , 4.9032 ] Wald p 0.08967 
OR original vs control, gemma3_12b : 2.0208 [ 0.9262 , 4.4092 ] Wald p 0.07717 
OR original vs control, qwen3_14b : 0.8528 [ 0.39 , 1.8649 ] Wald p 0.6899 

R R version 4.5.3 (2026-03-11) lme4 2.1.0 
```
