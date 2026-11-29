# Reusable helpers for the demo thesis.
#
# theme_thesis() names the website's webfonts rather than embedding them: the
# figures are written as SVG, so the browser resolves 'Source Serif 4' and
# 'IBM Plex Mono' from the fonts the page already loads. Figure text therefore
# matches the surrounding prose, stays crisp at any zoom, and remains
# selectable and searchable. R's pdf() device, which Quarto uses for the PDF
# version, does not know those fonts, so for PDF output the theme falls back
# to the standard serif and mono families.

INK <- "#1e2430"
GOLD <- "#9a6700"

# The accent colour of every figure in the thesis. Change it here and every
# figure follows on the next render (Exercise 3 in the guide).
ACCENT <- "#0f766e"

theme_thesis <- function(base_size = 11) {
  for_pdf <- isTRUE(tryCatch(knitr::is_latex_output(), error = function(e) FALSE))
  serif <- if (for_pdf) "serif" else "Source Serif 4"
  mono <- if (for_pdf) "mono" else "IBM Plex Mono"
  ggplot2::theme_minimal(base_size = base_size, base_family = serif) +
    ggplot2::theme(
      panel.background = ggplot2::element_rect(fill = "#ffffff", colour = NA),
      panel.border = ggplot2::element_rect(
        fill = NA, colour = grDevices::adjustcolor(INK, alpha.f = 0.18)
      ),
      panel.grid.major = ggplot2::element_line(
        colour = grDevices::adjustcolor(INK, alpha.f = 0.07), linewidth = 0.3
      ),
      panel.grid.minor = ggplot2::element_blank(),
      axis.text = ggplot2::element_text(
        family = mono, size = base_size * 0.95,
        colour = grDevices::adjustcolor(INK, alpha.f = 0.6)
      ),
      axis.title = ggplot2::element_text(
        colour = grDevices::adjustcolor(INK, alpha.f = 0.85)
      ),
      plot.background = ggplot2::element_rect(fill = "transparent", colour = NA),
      plot.margin = ggplot2::margin(6, 8, 4, 4)
    )
}

#' Read the processed data with both design variables as factors.
#'
#' Blocks and nitrogen rates are recorded as numbers, but both are treatment
#' structure, not measurements. Reading them as factors here, once, is what
#' keeps every downstream model correct: left as integers, R would silently
#' fit each as a single-df covariate.
load_trials <- function(path = here::here("data", "processed", "trials.csv")) {
  as_design(utils::read.csv(path))
}

#' Turn block and nitrogen rate into the factors the model needs.
as_design <- function(d) {
  d$block <- factor(d$block)
  d$n_rate_f <- factor(d$n_rate)
  d
}

#' The trial's model: a randomised complete block design with nitrogen rate as
#' a five-level treatment factor (4 df), adjusted for the four blocks (3 df).
fit_rcbd <- function(data) stats::lm(yield ~ block + n_rate_f, data = data)

#' Format a p-value the way a thesis should: never "0".
fmt_p <- function(p) ifelse(p < 0.001, "<0.001", formatC(p, format = "f", digits = 3))

#' Treatment means with the standard error of a mean from the pooled error term.
treatment_means <- function(model, data) {
  ms_resid <- stats::anova(model)["Residuals", "Mean Sq"]
  agg <- stats::aggregate(yield ~ n_rate, data = data, FUN = mean)
  counts <- stats::aggregate(yield ~ n_rate, data = data, FUN = length)
  agg$n <- counts$yield
  agg$se <- sqrt(ms_resid / agg$n)
  agg
}

#' Apply the analysis choices to the raw trial data.
#'
#' Flags the waterlogged plots in `is_outlier` and drops rows according to the
#' switches at the top of R/00-clean-data.R. Raw data is never edited; this
#' function is the written record of what was left out and why.
prepare_trials <- function(raw, exclude_waterlogged = FALSE, fertilised_only = FALSE) {
  raw$is_outlier <- !is.na(raw$note) & raw$note == "waterlogged after storm"
  keep <- rep(TRUE, nrow(raw))
  if (exclude_waterlogged) keep <- keep & !raw$is_outlier
  if (fertilised_only) keep <- keep & raw$n_rate > 0
  raw[keep, , drop = FALSE]
}

#' A fingerprint of everything the analysis is made from: every R script in
#' R/, every file under data/raw/, and run-all.R. It changes whenever any of
#' them changes in content, is added, renamed or removed, whatever the file
#' dates say (a copy restored from a backup keeps its old date).
pipeline_fingerprint <- function(root = ".") {
  files <- c(
    list.files(file.path(root, "R"), pattern = "\\.[Rr]$", full.names = TRUE),
    list.files(file.path(root, "data", "raw"), recursive = TRUE, full.names = TRUE),
    file.path(root, "run-all.R")
  )
  files <- sort(files[file.exists(files)])
  rel <- substring(normalizePath(files, winslash = "/"),
                   nchar(normalizePath(root, winslash = "/")) + 2)
  paste(rel, unname(tools::md5sum(files)))
}

#' Where run-all.R records the fingerprint of the inputs it last ran on.
pipeline_stamp <- function(root = ".") {
  file.path(root, "data", "processed", ".pipeline-stamp")
}

#' Called at the end of run-all.R: record what the results were made from.
write_pipeline_stamp <- function(root = ".") {
  writeLines(pipeline_fingerprint(root), pipeline_stamp(root))
}

#' Make sure the analysis is up to date before a chapter uses it.
#'
#' Every chapter calls this first. It stops with a plain instruction if a
#' package is missing, and re-runs run-all.R whenever a result is missing or
#' anything the analysis is made from has changed since it last ran. That is
#' what lets a student change one line in R/00-clean-data.R and simply click
#' Render.
ensure_pipeline <- function(root = ".") {
  deps <- trimws(readLines(file.path(root, "DEPENDENCIES"), warn = FALSE))
  deps <- deps[nzchar(deps) & !startsWith(deps, "#")]
  installed <- vapply(deps, function(p) nzchar(system.file(package = p)), logical(1))
  missing <- deps[!installed]
  if (length(missing) > 0) {
    stop(
      "Some packages are missing (", paste(missing, collapse = ", "), "). ",
      "Open setup.R and click Source.",
      call. = FALSE
    )
  }
  outputs <- file.path(
    root, "data", "processed", c("trials.csv", "fit_report.rds", "choices.rds")
  )
  stamp <- pipeline_stamp(root)
  up_to_date <- all(file.exists(outputs)) && file.exists(stamp) &&
    identical(readLines(stamp, warn = FALSE), pipeline_fingerprint(root))
  if (!up_to_date) source(file.path(root, "run-all.R"), local = new.env())
  invisible(NULL)
}

#' Tidy an anova() into the thesis's reporting shape: rates named plainly,
#' p-values never printed as 0, blanks instead of NA in the residual row.
anova_table <- function(model) {
  tab <- broom::tidy(stats::anova(model))
  tab$term <- sub("n_rate_f", "n_rate", tab$term, fixed = TRUE)
  tab$p.value <- ifelse(is.na(tab$p.value), "", fmt_p(tab$p.value))
  tab$statistic <- ifelse(is.na(tab$statistic), "", sprintf("%.2f", tab$statistic))
  tab
}

#' Partial eta squared for one term: SS_term / (SS_term + SS_residual).
partial_eta2 <- function(model, term = "n_rate_f") {
  a <- stats::anova(model)
  a[term, "Sum Sq"] / (a[term, "Sum Sq"] + a["Residuals", "Sum Sq"])
}

#' "p < 0.001" or "p = 0.774", ready to drop into a sentence.
report_p <- function(p) {
  ifelse(p < 0.001, "p < 0.001", paste("p =", fmt_p(p)))
}

#' A number with exactly two decimals, as text ("9.60", not "9.6").
f2 <- function(x) formatC(x, format = "f", digits = 2)

#' Small whole numbers as words, for prose ("five rates").
n_word <- function(k) {
  words <- c("one", "two", "three", "four", "five", "six", "seven", "eight", "nine")
  ifelse(k >= 1 & k <= 9, words[pmax(1, pmin(9, k))], as.character(k))
}

#' One sentence saying which plots the analysis used, from the switches.
describe_choices <- function(choices, n_analysed) {
  w <- choices$exclude_waterlogged
  f <- choices$fertilised_only
  if (!w && !f) {
    sprintf("All %d plots were analysed.", n_analysed)
  } else if (w && !f) {
    sprintf(
      "The %d waterlogged plots were excluded, leaving %d plots for analysis.",
      choices$n_waterlogged, n_analysed
    )
  } else if (!w && f) {
    sprintf(
      "Only the fertilised plots were analysed: the %d plots that received no nitrogen were left out, leaving %d.",
      choices$n_unfertilised, n_analysed
    )
  } else {
    sprintf(
      "The %d plots that received no nitrogen and the %d waterlogged plots were left out, leaving %d plots for analysis.",
      choices$n_unfertilised, choices$n_waterlogged, n_analysed
    )
  }
}
