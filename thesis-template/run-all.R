# run-all.R — rebuild everything, in order (§8.1: document the pipeline order;
# this script IS the documentation). Run from this directory:
#
#   Rscript run-all.R
#
# then `quarto render` to build the demo thesis itself.

here::i_am("run-all.R")

scripts <- c(
  "R/00-clean-data.R",
  "R/01-fit-models.R",
  "R/02-export-site-artifacts.R"
)

for (s in scripts) {
  message("== running ", s, " ==")
  source(here::here(s), local = new.env())
}

message("pipeline complete.")
