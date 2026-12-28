PRIMARY (original - control), Holm over 24
llama31_8b  geolife MinK           +0.00066 dz=+0.022   p=0.6201 holm=1.0000
llama31_8b  geolife CoDeC          +0.00001             p=0.9478 holm=1.0000
llama31_8b  geolife ExactCoord     16 vs 17             p=1.0000 holm=1.0000
llama31_8b  tdrive  MinK           -0.00108 dz=-0.037   p=0.4082 holm=1.0000
llama31_8b  tdrive  CoDeC          -0.00004             p=0.7885 holm=1.0000
llama31_8b  tdrive  ExactCoord     83 vs 86             p=0.4531 holm=1.0000
olmo2_13b   geolife MinK           -0.00430 dz=-0.053   p=0.2404 holm=1.0000
olmo2_13b   geolife CoDeC          +0.00018             p=0.7315 holm=1.0000
olmo2_13b   geolife ExactCoord     16 vs 18             p=0.5000 holm=1.0000
olmo2_13b   tdrive  MinK           -0.00189 dz=-0.052   p=0.2452 holm=1.0000
olmo2_13b   tdrive  CoDeC          +0.00023             p=0.1438 holm=1.0000
olmo2_13b   tdrive  ExactCoord     82 vs 81             p=1.0000 holm=1.0000
gemma3_12b  geolife MinK           -0.00059 dz=-0.045   p=0.3106 holm=1.0000
gemma3_12b  geolife CoDeC          +0.00009             p=0.4547 holm=1.0000
gemma3_12b  geolife ExactCoord     16 vs 17             p=1.0000 holm=1.0000
gemma3_12b  tdrive  MinK           -0.00118 dz=-0.076   p=0.0939 holm=1.0000
gemma3_12b  tdrive  CoDeC          +0.00004             p=0.6561 holm=1.0000
gemma3_12b  tdrive  ExactCoord     78 vs 75             p=0.3750 holm=1.0000
qwen3_14b   geolife MinK           -0.00006 dz=-0.005   p=0.9092 holm=1.0000
qwen3_14b   geolife CoDeC          +0.00003             p=0.7396 holm=1.0000
qwen3_14b   geolife ExactCoord     17 vs 17             p=1.0000 holm=1.0000
qwen3_14b   tdrive  MinK           -0.00127 dz=-0.086   p=0.0540 holm=1.0000
qwen3_14b   tdrive  CoDeC          +0.00007             p=0.3648 holm=1.0000
qwen3_14b   tdrive  ExactCoord     76 vs 78             p=0.6250 holm=1.0000

PLACEBO (control - control2), unadjusted
llama31_8b  geolife MinK           -0.00216 p=0.1034
llama31_8b  geolife CoDeC          +0.00020 p=0.2872
llama31_8b  geolife ExactCoord     17 vs 17 p=1.0000
llama31_8b  tdrive  MinK           +0.00115 p=0.3801
llama31_8b  tdrive  CoDeC          -0.00004 p=0.7580
llama31_8b  tdrive  ExactCoord     86 vs 83 p=0.4531
olmo2_13b   geolife MinK           -0.00359 p=0.3834
olmo2_13b   geolife CoDeC          +0.00059 p=0.3146
olmo2_13b   geolife ExactCoord     18 vs 16 p=0.5000
olmo2_13b   tdrive  MinK           -0.00024 p=0.8794
olmo2_13b   tdrive  CoDeC          -0.00014 p=0.3791
olmo2_13b   tdrive  ExactCoord     81 vs 83 p=0.6875
gemma3_12b  geolife MinK           +0.00045 p=0.4380
gemma3_12b  geolife CoDeC          +0.00005 p=0.7190
gemma3_12b  geolife ExactCoord     17 vs 15 p=0.5000
gemma3_12b  tdrive  MinK           +0.00006 p=0.9131
gemma3_12b  tdrive  CoDeC          -0.00001 p=0.9442
gemma3_12b  tdrive  ExactCoord     75 vs 74 p=1.0000
qwen3_14b   geolife MinK           -0.00031 p=0.5148
qwen3_14b   geolife CoDeC          +0.00002 p=0.8520
qwen3_14b   geolife ExactCoord     17 vs 19 p=0.5000
qwen3_14b   tdrive  MinK           +0.00031 p=0.5540
qwen3_14b   tdrive  CoDeC          -0.00008 p=0.2600
qwen3_14b   tdrive  ExactCoord     78 vs 76 p=0.6875

EQUAL-TOKEN-COUNT pairs (original - control)
llama31_8b  geolife n=461 MinK +0.00190 p=0.1684 | CoDeC -0.00006 p=0.7706
llama31_8b  tdrive  n=290 MinK -0.00132 p=0.2546 | CoDeC -0.00009 p=0.6046
olmo2_13b   geolife n=461 MinK -0.00451 p=0.2366 | CoDeC +0.00007 p=0.9010
olmo2_13b   tdrive  n=290 MinK -0.00356 p=0.0291 | CoDeC -0.00001 p=0.9642
gemma3_12b  geolife n=461 MinK -0.00058 p=0.3282 | CoDeC +0.00012 p=0.3356
gemma3_12b  tdrive  n=284 MinK -0.00092 p=0.0930 | CoDeC +0.00014 p=0.1275
qwen3_14b   geolife n=461 MinK +0.00022 p=0.6341 | CoDeC -0.00008 p=0.3688
qwen3_14b   tdrive  n=284 MinK -0.00030 p=0.5835 | CoDeC -0.00003 p=0.7099
