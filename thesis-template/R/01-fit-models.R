# 01-fit-models.R — fit the trial's models and save the results
#
# Heavy computation lives in scripts (§8.1), not in thesis chunks. The thesis
# chapters readRDS() these objects and present them; rendering stays fast.

here::i_am("R/01-fit-models.R")
library(here)
source(here("R", "functions.R"))

set.seed(42) # §8.2 — nothing here is stochastic today, but the habit is the point

trials <- load_trials()
clean <- trials[!trials$is_outlier, ]

# The models the thesis reports:
#   fit_all      RCBD, nitrogen rate as a factor, every plot
#   fit_clean    the same, waterlogged plots excluded
#   fit_noblock  without the blocking factor, for the model-comparison table
fit_all <- fit_rcbd(trials)
fit_clean <- fit_rcbd(clean)
fit_noblock <- stats::lm(yield ~ n_rate_f, data = trials)

saveRDS(fit_all, here("data", "processed", "fit_all.rds"))
saveRDS(fit_clean, here("data", "processed", "fit_clean.rds"))
saveRDS(fit_noblock, here("data", "processed", "fit_noblock.rds"))

a <- anova(fit_all)
message(sprintf(
  "fitted: n=%d | block df=%d F=%.2f | n_rate df=%d F=%.1f | resid df=%d | R2=%.3f",
  nrow(trials),
  a["block", "Df"], a["block", "F value"],
  a["n_rate_f", "Df"], a["n_rate_f", "F value"],
  a["Residuals", "Df"], summary(fit_all)$r.squared
))
