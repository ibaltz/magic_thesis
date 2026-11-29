# run-all.R: rebuild the analysis, in order.
#
# You rarely need to run this yourself: every chapter checks whether the
# analysis is out of date and runs this script when it is. It is still the
# written record of the order the steps happen in. To run it by hand, from
# this folder:
#
#   Rscript run-all.R

here::i_am("run-all.R")

scripts <- c(
  "R/00-clean-data.R",
  "R/01-fit-models.R"
)

for (s in scripts) {
  message("== running ", s, " ==")
  source(here::here(s), local = new.env())
}

message("analysis up to date.")
