# SQ2 pooled mixed-effects logistic model (PLAN.md section 3, SQ2 run 1 plan of 2026-12-07, secondary analysis).
# Called by analysis/sq2_mixed.py with the path of a CSV (person, model, cell, variant, hit); prints a plain report.
suppressPackageStartupMessages(library(lme4))
args <- commandArgs(trailingOnly = TRUE)
d <- read.csv(args[1], stringsAsFactors = FALSE)
d$variant <- factor(d$variant, levels = c("control", "original"))
d$model <- factor(d$model, levels = c("llama31_8b", "olmo2_13b", "gemma3_12b", "qwen3_14b"))
d$cell <- factor(d$cell, levels = c(250, 500, 1000))
d$person <- factor(d$person)
ctl <- glmerControl(optimizer = "bobyqa")
cat("n", nrow(d), "persons", nlevels(d$person), "hits", sum(d$hit), "\n")

fit <- function(f, nagq) glmer(f, data = d, family = binomial, control = ctl, nAGQ = nagq)
f1 <- hit ~ variant + model + cell + (1 | person)
f0 <- hit ~ model + cell + (1 | person)
for (nagq in c(1, 25)) {
  m1 <- fit(f1, nagq); m0 <- fit(f0, nagq)
  cat("\n== planned model, nAGQ =", nagq, "(1 = Laplace) ==\n")
  msgs <- m1@optinfo$conv$lme4$messages
  cat("convergence messages:", if (is.null(msgs)) "none" else paste(msgs, collapse = "; "), "\n")
  cat("singular:", isSingular(m1), "\n")
  print(round(coef(summary(m1)), 4))
  cat("random intercept SD (person):", round(attr(VarCorr(m1)$person, "stddev"), 4), "\n")
  lrt <- anova(m0, m1)
  cat("LRT variant: chisq", round(lrt$Chisq[2], 4), "df", lrt$Df[2], "p", signif(lrt$`Pr(>Chisq)`[2], 4), "\n")
  b <- fixef(m1)["variantoriginal"]; se <- sqrt(diag(vcov(m1)))["variantoriginal"]
  cat("OR original vs control (Wald):", round(exp(b), 4), "[", round(exp(b - 1.96 * se), 4), ",",
      round(exp(b + 1.96 * se), 4), "]\n")
  if (nagq == 1) {
    pr <- confint(m1, parm = "variantoriginal", method = "profile", quiet = TRUE)
    cat("OR original vs control (profile 95%):", round(exp(pr[1]), 4), round(exp(pr[2]), 4), "\n")
  }
}

cat("\n== exploratory: variant x model (not planned) ==\n")
m1 <- fit(f1, 1)
m2 <- fit(hit ~ variant * model + cell + (1 | person), 1)
lrt <- anova(m1, m2)
cat("LRT variant:model: chisq", round(lrt$Chisq[2], 4), "df", lrt$Df[2], "p", signif(lrt$`Pr(>Chisq)`[2], 4), "\n")
V <- vcov(m2); B <- fixef(m2)
for (lv in levels(d$model)) {
  w <- setNames(rep(0, length(B)), names(B)); w["variantoriginal"] <- 1
  if (lv != "llama31_8b") w[paste0("variantoriginal:model", lv)] <- 1
  est <- sum(w * B); se <- sqrt(as.numeric(t(w) %*% as.matrix(V) %*% w))
  cat("OR original vs control,", lv, ":", round(exp(est), 4), "[", round(exp(est - 1.96 * se), 4), ",",
      round(exp(est + 1.96 * se), 4), "] Wald p", signif(2 * pnorm(-abs(est / se)), 4), "\n")
}
cat("\nR", R.version.string, "lme4", as.character(packageVersion("lme4")), "\n")
