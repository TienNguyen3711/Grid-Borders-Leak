# SQ2 pooled mixed-effects logistic model (run 1, secondary analysis)

- runs `results/20261207_sq2_{m}`, 936 queries; reference levels: control, llama31_8b, 250 m
- planned model: hit ~ variant + model + cell + (1 | person); variant x model is exploratory

```
n 936 persons 39 hits 551 

== planned model, nAGQ = 1 (1 = Laplace) ==
convergence messages: none 
singular: FALSE 
                Estimate Std. Error z value Pr(>|z|)
(Intercept)       0.7468     0.4612  1.6194   0.1054
variantoriginal  -0.3397     0.1806 -1.8808   0.0600
modelolmo2_13b   -1.4731     0.2634 -5.5937   0.0000
modelgemma3_12b   0.2522     0.2514  1.0029   0.3159
modelqwen3_14b    0.5786     0.2555  2.2649   0.0235
cell500           0.4107     0.2208  1.8600   0.0629
cell1000          0.4351     0.2210  1.9691   0.0489
random intercept SD (person): 2.399 
LRT variant: chisq 3.5597 df 1 p 0.0592 
OR original vs control (Wald): 0.712 [ 0.4997 , 1.0144 ]
OR original vs control (profile 95%): 0.4987 1.0132 

== planned model, nAGQ = 25 (1 = Laplace) ==
convergence messages: none 
singular: FALSE 
                Estimate Std. Error z value Pr(>|z|)
(Intercept)       0.7487     0.4658  1.6074   0.1080
variantoriginal  -0.3399     0.1807 -1.8813   0.0599
modelolmo2_13b   -1.4746     0.2636 -5.5947   0.0000
modelgemma3_12b   0.2523     0.2515  1.0032   0.3158
modelqwen3_14b    0.5789     0.2555  2.2655   0.0235
cell500           0.4108     0.2208  1.8604   0.0628
cell1000          0.4353     0.2210  1.9695   0.0489
random intercept SD (person): 2.4347 
LRT variant: chisq 3.5616 df 1 p 0.05913 
OR original vs control (Wald): 0.7118 [ 0.4996 , 1.0143 ]

== exploratory: variant x model (not planned) ==
LRT variant:model: chisq 3.1851 df 3 p 0.364 
OR original vs control, llama31_8b : 0.8293 [ 0.4149 , 1.6578 ] Wald p 0.5964 
OR original vs control, olmo2_13b : 1 [ 0.4901 , 2.0404 ] Wald p 1 
OR original vs control, gemma3_12b : 0.7265 [ 0.3601 , 1.4657 ] Wald p 0.3722 
OR original vs control, qwen3_14b : 0.4154 [ 0.2002 , 0.8623 ] Wald p 0.01839 

R R version 4.5.3 (2026-03-11) lme4 2.1.0 
```
