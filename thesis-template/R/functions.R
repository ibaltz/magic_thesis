# Reusable helpers for the demo thesis.
#
# theme_thesis() names the website's webfonts rather than embedding them: the
# figures are written as SVG, so the browser resolves 'Source Serif 4' and
# 'IBM Plex Mono' from the fonts the page already loads. Figure text therefore
# matches the surrounding prose, stays crisp at any zoom, and remains
# selectable and searchable.

INK <- "#1e2430"
TEAL <- "#0f766e"
GOLD <- "#9a6700"

theme_thesis <- function(base_size = 11) {
  ggplot2::theme_minimal(base_size = base_size, base_family = "Source Serif 4") +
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
        family = "IBM Plex Mono", size = base_size * 0.95,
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
#' structure, not measurements. Reading them as factors here — once — is what
#' keeps every downstream model correct: left as integers, R would silently
#' fit each as a single-df covariate.
load_trials <- function(path = here::here("data", "processed", "trials.csv")) {
  d <- utils::read.csv(path)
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
