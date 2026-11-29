# 01-fit-models.R: fit the model the thesis reports and save it
#
# Heavy computation lives in scripts, not in thesis chapters. The chapters
# readRDS() the saved model and present it, so rendering stays fast.

here::i_am("R/01-fit-models.R")
library(here)
source(here("R", "functions.R"))

set.seed(42) # nothing here is random today, but the habit is the point

trials <- load_trials()

# A randomised complete block design, nitrogen rate as a factor, fitted to
# the plots chosen in R/00-clean-data.R.
fit_report <- fit_rcbd(trials)
saveRDS(fit_report, here("data", "processed", "fit_report.rds"))

a <- anova(fit_report)
message(sprintf(
  "fitted: n=%d | block df=%d F=%.2f | n_rate df=%d F=%.2f | resid df=%d | R2=%.3f",
  nrow(trials),
  a["block", "Df"], a["block", "F value"],
  a["n_rate_f", "Df"], a["n_rate_f", "F value"],
  a["Residuals", "Df"], summary(fit_report)$r.squared
))
