# 00-clean-data.R: build data/processed/ from data/raw/
#
# ---- Your choices ------------------------------------------------
# Change a FALSE to TRUE, save, and click Render on a chapter: it is rebuilt
# from the new data. To rebuild every chapter, type in the Terminal:
#   quarto render --to html
exclude_waterlogged <- FALSE  # TRUE drops the two storm-damaged plots
fertilised_only     <- FALSE  # TRUE analyses only plots that got nitrogen
# ------------------------------------------------------------------
#
# Raw data is sacred. This script reads data/raw/trials.csv and never writes
# to data/raw/. Every exclusion lives here, in code, so this file is itself
# the record of what was done to the data.

here::i_am("R/00-clean-data.R")
library(here)
source(here("R", "functions.R"))

raw <- read.csv(here("data", "raw", "trials.csv"), stringsAsFactors = FALSE)

# Check the file we were handed. Fail loudly, not quietly.
stopifnot(
  nrow(raw) == 240,
  !any(is.na(raw$yield)),
  all(raw$n_rate %in% c(0, 50, 100, 150, 200)),
  all(raw$yield > 0)
)

# Two plots were waterlogged after a storm, as the field notes record.
# prepare_trials() always flags them; the switches above decide whether
# they stay in the analysis.
trials <- prepare_trials(raw, exclude_waterlogged, fertilised_only)

dir.create(here("data", "processed"), showWarnings = FALSE, recursive = TRUE)
write.csv(trials, here("data", "processed", "trials.csv"), row.names = FALSE)

# The chapters read these to describe, in words, which plots were analysed.
saveRDS(
  list(
    exclude_waterlogged = exclude_waterlogged,
    fertilised_only = fertilised_only,
    n_raw = nrow(raw),
    n_waterlogged = sum(prepare_trials(raw)$is_outlier),
    n_unfertilised = sum(raw$n_rate == 0)
  ),
  here("data", "processed", "choices.rds")
)

# `block` and `n_rate` stay numeric in the file, because a CSV cannot carry
# factor levels. Every reader goes through load_trials() (R/functions.R),
# which restores both as factors so no model can treat them as covariates.

message(sprintf(
  "cleaned: %d of %d plots kept -> data/processed/trials.csv",
  nrow(trials), nrow(raw)
))
