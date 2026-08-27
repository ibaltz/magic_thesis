# 00-clean-data.R — build data/processed/ from data/raw/
#
# Rule 1: raw data is sacred. This script READS data/raw/trials.csv and never
# writes to data/raw/. Every correction or flag lives here, in code, so the
# script is itself the documentation of what was done to the data.

here::i_am("R/00-clean-data.R")
library(here)

trials <- read.csv(here("data", "raw", "trials.csv"), stringsAsFactors = FALSE)

# Validate the file we were handed. Fail loudly, not quietly.
stopifnot(
  nrow(trials) == 240,
  !any(is.na(trials$yield)),
  all(trials$n_rate %in% c(0, 50, 100, 150, 200)),
  all(trials$yield > 0)
)

# Two plots were waterlogged after a storm; the field notes recorded it.
# We do NOT delete them here — we flag them, so every analysis can decide
# (and report) whether they are included. Chapter 1's re-render demo flips
# exactly this switch.
trials$is_outlier <- trials$note == "waterlogged after storm"

dir.create(here("data", "processed"), showWarnings = FALSE, recursive = TRUE)
write.csv(trials, here("data", "processed", "trials.csv"), row.names = FALSE)

# `block` and `n_rate` stay numeric in the file — a CSV cannot carry factor
# levels. Every reader goes through load_trials() (R/functions.R), which
# restores both as factors so no model can silently treat them as covariates.

message(sprintf(
  "cleaned: %d plots, %d flagged as outliers -> data/processed/trials.csv",
  nrow(trials), sum(trials$is_outlier)
))
