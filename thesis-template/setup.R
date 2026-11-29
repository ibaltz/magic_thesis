# setup.R: get this thesis ready to render on your computer.
#
# Open this file in RStudio and click "Source" (top right of this pane).
# It installs any R packages the thesis needs that you do not have yet, then
# checks that R and Quarto are ready. It is safe to run as often as you like:
# packages you already have are left alone.

if (!file.exists("DEPENDENCIES")) {
  stop(
    "Run this from the thesis folder: open thesis.Rproj first, then open ",
    "setup.R and click Source.",
    call. = FALSE
  )
}

deps <- trimws(readLines("DEPENDENCIES", warn = FALSE))
deps <- deps[nzchar(deps) & !startsWith(deps, "#")]
has_package <- function(p) nzchar(system.file(package = p))

missing <- deps[!vapply(deps, has_package, logical(1))]
if (length(missing) > 0) {
  message("Installing ", length(missing), " package(s): ", paste(missing, collapse = ", "))
  install.packages(missing, repos = "https://cloud.r-project.org")
}

# ---- the checklist ---------------------------------------------------------

ok <- function(passed, label, advice = "") {
  cat(if (passed) "  ✓ " else "  ✗ ", label,
      if (!passed && nzchar(advice)) paste0("\n      ", advice) else "", "\n", sep = "")
  passed
}

r_ok <- getRversion() >= "4.3"
still_missing <- deps[!vapply(deps, has_package, logical(1))]

# RStudio carries its own copy of Quarto, so "not on PATH" is fine inside it.
quarto_ok <- nzchar(Sys.which("quarto")) ||
  grepl("quarto", Sys.getenv("RSTUDIO_PANDOC"), fixed = TRUE)

cat("\nIs this thesis ready to render?\n\n")
results <- c(
  ok(r_ok, paste("R", getRversion()), "Install R 4.3 or newer from https://cran.r-project.org"),
  ok(length(still_missing) == 0, "R packages",
     paste("Could not install:", paste(still_missing, collapse = ", "),
           "- check your internet connection and run this file again.")),
  ok(quarto_ok, "Quarto", "Install Quarto from https://quarto.org/docs/get-started/")
)

if (all(results)) {
  cat("\nAll set. Open any chapter in chapters/ and click Render.\n")
} else {
  cat("\nFix the items marked ✗ above, then run this file again.\n")
}
