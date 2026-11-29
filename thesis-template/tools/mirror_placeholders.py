#!/usr/bin/env python3
"""Placeholder artifact generator: a Python mirror of the R pipeline.

WHY THIS EXISTS
---------------
The authoritative example outputs for the website are produced by the R +
Quarto pipeline in this directory (`run-all.R`), which runs in CI because R and
Quarto are not available in every development environment. The website imports
every artifact at build time, so the files must exist even where R does not.

This script mirrors `R/00-clean-data.R` and `R/01-fit-models.R`: it reads the
same committed raw dataset and fits the same randomised complete block model

    yield ~ block + factor(n_rate)

by ordinary least squares, using only the Python standard library. Its numbers
therefore agree with R's; only the rendering differs (real ggplot2/gt output
versus stand-ins drawn here). CI overwrites every file this script writes.

Any value shown on the site is read from these artifacts, never hard-coded in
the prose, so that swap updates the site's figures, tables and text together.

Usage:  python3 tools/mirror_placeholders.py [--out DIR]
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
from pathlib import Path

# --- the dataset ------------------------------------------------------------
# A winter wheat nitrogen-response trial: five N rates x four randomised
# blocks, 240 plots, grain yield in t/ha.
# data/raw/trials.csv is canonical and read-only; the simulation below is kept
# only to document how that file was produced (seed 42), and is used solely if
# the raw file is missing.

SEED = 42
N_RATES = [0, 50, 100, 150, 200]
REPS = 48
INTERCEPT = 6.5
SLOPE = 0.02
KNEE = 150
NOISE_SD = 0.6

# Two waterlogged plots, recorded at the highest N rate. Chapter 1's demo
# excludes these to show every derived number moving in lockstep.
OUTLIERS = [
    {"plot_id": "P118", "n_rate": 200, "yield": 1.94, "note": "waterlogged after storm"},
    {"plot_id": "P203", "n_rate": 200, "yield": 2.31, "note": "waterlogged after storm"},
]

RAW_CSV = Path(__file__).resolve().parents[1] / "data" / "raw" / "trials.csv"


def simulate() -> list[dict]:
    rng = random.Random(SEED)
    rows: list[dict] = []
    plot = 1
    for rate in N_RATES:
        for _ in range(REPS):
            y = INTERCEPT + SLOPE * min(rate, KNEE) + rng.gauss(0, NOISE_SD)
            rows.append(
                {
                    "plot_id": f"P{plot:03d}",
                    "block": (plot % 4) + 1,
                    "n_rate": rate,
                    "yield": round(y, 2),
                    "note": "",
                }
            )
            plot += 1
    by_id = {r["plot_id"]: r for r in rows}
    for o in OUTLIERS:
        row = by_id[o["plot_id"]]
        row["n_rate"] = o["n_rate"]
        row["yield"] = o["yield"]
        row["note"] = o["note"]
    return rows


def load_rows() -> list[dict]:
    """Read the canonical raw data. Raw data is sacred: never rewritten."""
    if RAW_CSV.exists():
        with RAW_CSV.open(encoding="utf-8") as fh:
            rows = [
                {
                    "plot_id": r["plot_id"],
                    "block": int(r["block"]),
                    "n_rate": int(r["n_rate"]),
                    "yield": float(r["yield"]),
                    "note": r["note"],
                }
                for r in csv.DictReader(fh)
            ]
        return rows
    rows = simulate()
    RAW_CSV.parent.mkdir(parents=True, exist_ok=True)
    with RAW_CSV.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["plot_id", "block", "n_rate", "yield", "note"])
        w.writeheader()
        w.writerows(rows)
    print(f"wrote canonical raw dataset: {RAW_CSV} ({len(rows)} rows)")
    return rows


# --- linear algebra ---------------------------------------------------------


def solve(a: list[list[float]], b: list[float]) -> list[float]:
    """Gaussian elimination with partial pivoting."""
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(m[r][col]))
        if abs(m[pivot][col]) < 1e-12:
            raise ValueError("singular design matrix")
        m[col], m[pivot] = m[pivot], m[col]
        pv = m[col][col]
        for r in range(col + 1, n):
            f = m[r][col] / pv
            if f:
                for c in range(col, n + 1):
                    m[r][c] -= f * m[col][c]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        s = m[r][n] - sum(m[r][c] * x[c] for c in range(r + 1, n))
        x[r] = s / m[r][r]
    return x


def ols(X: list[list[float]], y: list[float]) -> tuple[list[float], float]:
    """Least squares via normal equations; returns (coefficients, SSE)."""
    p = len(X[0])
    xtx = [[sum(row[i] * row[j] for row in X) for j in range(p)] for i in range(p)]
    xty = [sum(row[i] * yi for row, yi in zip(X, y)) for i in range(p)]
    beta = solve(xtx, xty)
    sse = sum((yi - sum(b * v for b, v in zip(beta, row))) ** 2 for row, yi in zip(X, y))
    return beta, sse


def design(rows: list[dict], terms: list[str]) -> list[list[float]]:
    """Build a model matrix with treatment contrasts, as R's lm() does.

    Terms: "1" (intercept), "block" (3 dummies), "n_rate_f" (4 dummies).
    The first level of each factor is the reference, matching R.
    """
    blocks = sorted({r["block"] for r in rows})
    rates = sorted({r["n_rate"] for r in rows})
    X = []
    for r in rows:
        row: list[float] = []
        for t in terms:
            if t == "1":
                row.append(1.0)
            elif t == "block":
                row += [1.0 if r["block"] == b else 0.0 for b in blocks[1:]]
            elif t == "n_rate_f":
                row += [1.0 if r["n_rate"] == v else 0.0 for v in rates[1:]]
            else:
                raise ValueError(f"unknown term {t}")
        X.append(row)
    return X


# --- F distribution ---------------------------------------------------------
# Regularised incomplete beta (Lentz's continued fraction) -> upper-tail F.
# Needed because the block term's p-value is nowhere near zero and cannot be
# printed as a constant.


def _betacf(a: float, b: float, x: float, itmax: int = 300, eps: float = 3e-16) -> float:
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < 1e-30:
        d = 1e-30
    d = 1.0 / d
    h = d
    for m in range(1, itmax + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        c = 1.0 + aa / c
        if abs(d) < 1e-30:
            d = 1e-30
        if abs(c) < 1e-30:
            c = 1e-30
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        c = 1.0 + aa / c
        if abs(d) < 1e-30:
            d = 1e-30
        if abs(c) < 1e-30:
            c = 1e-30
        d = 1.0 / d
        de = d * c
        h *= de
        if abs(de - 1.0) < eps:
            break
    return h


def betainc(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    lb = (
        math.lgamma(a + b)
        - math.lgamma(a)
        - math.lgamma(b)
        + a * math.log(x)
        + b * math.log1p(-x)
    )
    if x < (a + 1.0) / (a + b + 2.0):
        return math.exp(lb) * _betacf(a, b, x) / a
    return 1.0 - math.exp(lb) * _betacf(b, a, 1.0 - x) / b


def f_pvalue(f: float, df1: int, df2: int) -> float:
    """Upper-tail probability of the F distribution."""
    if f <= 0:
        return 1.0
    return betainc(df2 / 2.0, df1 / 2.0, df2 / (df2 + df1 * f))


def fmt_p(p: float) -> str:
    return "<0.001" if p < 0.001 else f"{p:.3f}"


def fmt(value: float, digits: int = 2) -> str:
    return f"{value:.{digits}f}"


# --- the model --------------------------------------------------------------


class Rcbd:
    """yield ~ block + factor(n_rate), with sequential (Type I) sums of squares
    in the same term order R's anova() uses."""

    def __init__(self, rows: list[dict]) -> None:
        y = [r["yield"] for r in rows]
        n = len(rows)
        self.rows = rows
        self.n = n
        self.mean_yield = sum(y) / n
        self.sd_yield = math.sqrt(
            sum((v - self.mean_yield) ** 2 for v in y) / (n - 1)
        )

        blocks = sorted({r["block"] for r in rows})
        rates = sorted({r["n_rate"] for r in rows})
        self.blocks = blocks
        self.rates = rates
        self.df_block = len(blocks) - 1
        self.df_treat = len(rates) - 1

        # nested fits give sequential SS
        _, sse_null = ols(design(rows, ["1"]), y)
        _, sse_block = ols(design(rows, ["1", "block"]), y)
        beta, sse_full = ols(design(rows, ["1", "block", "n_rate_f"]), y)

        self.ss_total = sse_null
        self.ss_block = sse_null - sse_block
        self.ss_treat = sse_block - sse_full
        self.ss_resid = sse_full
        self.df_resid = n - 1 - self.df_block - self.df_treat
        self.ms_block = self.ss_block / self.df_block
        self.ms_treat = self.ss_treat / self.df_treat
        self.ms_resid = self.ss_resid / self.df_resid
        self.f_block = self.ms_block / self.ms_resid
        self.f_treat = self.ms_treat / self.ms_resid
        self.p_block = f_pvalue(self.f_block, self.df_block, self.df_resid)
        self.p_treat = f_pvalue(self.f_treat, self.df_treat, self.df_resid)
        self.r2 = 1 - self.ss_resid / self.ss_total
        self.rmse = math.sqrt(self.ss_resid / n)
        self.aic = (
            n * math.log(2 * math.pi)
            + n * math.log(self.ss_resid / n)
            + n
            + 2 * (1 + self.df_block + self.df_treat + 1)
        )
        self.coefs = beta

        # treatment means and their standard errors (pooled error term)
        groups: dict[int, list[float]] = {v: [] for v in rates}
        for r in rows:
            groups[r["n_rate"]].append(r["yield"])
        self.group_n = {k: len(v) for k, v in groups.items()}
        self.group_mean = {k: sum(v) / len(v) for k, v in groups.items()}
        self.group_se = {
            k: math.sqrt(self.ms_resid / len(v)) for k, v in groups.items()
        }


def fit_no_block(rows: list[dict]) -> tuple[list[float], float, float, float]:
    """yield ~ factor(n_rate) only: the second column of the model table."""
    y = [r["yield"] for r in rows]
    n = len(rows)
    _, sse_null = ols(design(rows, ["1"]), y)
    beta, sse = ols(design(rows, ["1", "n_rate_f"]), y)
    r2 = 1 - sse / sse_null
    k = len(beta)
    aic = n * math.log(2 * math.pi) + n * math.log(sse / n) + n + 2 * (k + 1)
    return beta, sse, r2, aic


# --- figure -----------------------------------------------------------------
# Treatment means with 95% confidence intervals over the individual plots.
# Fonts are named, not embedded, so the figure inherits the site's webfonts;
# colours use the site's ink/teal palette.

FIG_W, FIG_H = 660, 420
PAD = {"l": 68, "r": 18, "t": 16, "b": 56}
INK = "#1e2430"
ACCENT = "#0f766e"
ALT_ACCENT = "#9a3412"  # Exercise 3's alternative accent colour
GOLD = "#9a6700"


def svg_figure(fit: Rcbd, *, highlight_outliers: bool, accent: str = ACCENT) -> str:
    plot_w = FIG_W - PAD["l"] - PAD["r"]
    plot_h = FIG_H - PAD["t"] - PAD["b"]
    x_min, x_max = -12, 212
    y_min, y_max = 1.4, 11.4

    def px(v: float) -> float:
        return PAD["l"] + (v - x_min) / (x_max - x_min) * plot_w

    def py(v: float) -> float:
        return PAD["t"] + plot_h - (v - y_min) / (y_max - y_min) * plot_h

    parts: list[str] = []
    parts.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {FIG_W} {FIG_H}" '
        f'width="{FIG_W}" height="{FIG_H}" role="img" '
        'aria-labelledby="figyield-title figyield-desc" class="rtg-figure-svg">'
    )
    parts.append(
        "<title id=\"figyield-title\">Grain yield by nitrogen rate</title>"
        '<desc id="figyield-desc">Grain yield for 240 plots at five nitrogen '
        "rates, showing individual plots and the treatment mean at each rate "
        "with its 95% confidence interval. Mean yield rises from about 6.5 "
        "t/ha at zero nitrogen to about 9.6 t/ha at 150 kg/ha and does not "
        "increase further at 200 kg/ha.</desc>"
    )
    parts.append(
        f'<rect x="{PAD["l"]}" y="{PAD["t"]}" width="{plot_w}" height="{plot_h}" '
        'fill="#ffffff" stroke="rgba(30,36,48,0.18)" stroke-width="1"/>'
    )
    for gy in [2, 3, 4, 5, 6, 7, 8, 9, 10, 11]:
        parts.append(
            f'<line x1="{PAD["l"]}" y1="{py(gy):.1f}" x2="{PAD["l"] + plot_w}" '
            f'y2="{py(gy):.1f}" stroke="rgba(30,36,48,0.07)" stroke-width="1"/>'
        )
    for gx in N_RATES:
        parts.append(
            f'<line x1="{px(gx):.1f}" y1="{PAD["t"]}" x2="{px(gx):.1f}" '
            f'y2="{PAD["t"] + plot_h}" stroke="rgba(30,36,48,0.07)" stroke-width="1"/>'
        )

    # individual plots, offset slightly left of the mean marker
    outlier_ids = {o["plot_id"] for o in OUTLIERS}
    for r in fit.rows:
        is_out = r["plot_id"] in outlier_ids
        cx = px(r["n_rate"]) - 7
        if is_out and highlight_outliers:
            parts.append(
                f'<circle cx="{cx:.1f}" cy="{py(r["yield"]):.1f}" r="4.6" '
                f'fill="none" stroke="{GOLD}" stroke-width="1.6"/>'
            )
            parts.append(
                f'<circle cx="{cx:.1f}" cy="{py(r["yield"]):.1f}" r="2.6" '
                f'fill="{GOLD}" fill-opacity="0.85"/>'
            )
        else:
            parts.append(
                f'<circle cx="{cx:.1f}" cy="{py(r["yield"]):.1f}" r="2.6" '
                f'fill="{INK}" fill-opacity="0.28"/>'
            )

    # line joining the treatment means
    pts = " ".join(
        f"{px(v) + 7:.1f},{py(fit.group_mean[v]):.1f}" for v in fit.rates
    )
    parts.append(
        f'<polyline points="{pts}" fill="none" stroke="{accent}" '
        'stroke-width="1.6" stroke-dasharray="4 3"/>'
    )

    # mean +/- 95% CI
    for v in fit.rates:
        cx = px(v) + 7
        m = fit.group_mean[v]
        half = 1.96 * fit.group_se[v]
        parts.append(
            f'<line x1="{cx:.1f}" y1="{py(m - half):.1f}" x2="{cx:.1f}" '
            f'y2="{py(m + half):.1f}" stroke="{accent}" stroke-width="1.8"/>'
        )
        for end in (m - half, m + half):
            parts.append(
                f'<line x1="{cx - 4:.1f}" y1="{py(end):.1f}" x2="{cx + 4:.1f}" '
                f'y2="{py(end):.1f}" stroke="{accent}" stroke-width="1.8"/>'
            )
        parts.append(
            f'<circle cx="{cx:.1f}" cy="{py(m):.1f}" r="4.2" fill="{accent}"/>'
        )

    for gx in N_RATES:
        parts.append(
            f'<line x1="{px(gx):.1f}" y1="{PAD["t"] + plot_h}" x2="{px(gx):.1f}" '
            f'y2="{PAD["t"] + plot_h + 5}" stroke="rgba(30,36,48,0.4)" stroke-width="1"/>'
        )
        parts.append(
            f'<text x="{px(gx):.1f}" y="{PAD["t"] + plot_h + 20}" text-anchor="middle" '
            f'font-family="\'IBM Plex Mono\', ui-monospace, monospace" font-size="11.5" '
            f'fill="rgba(30,36,48,0.6)">{gx}</text>'
        )
    for gy in [2, 4, 6, 8, 10]:
        parts.append(
            f'<line x1="{PAD["l"] - 5}" y1="{py(gy):.1f}" x2="{PAD["l"]}" '
            f'y2="{py(gy):.1f}" stroke="rgba(30,36,48,0.4)" stroke-width="1"/>'
        )
        parts.append(
            f'<text x="{PAD["l"] - 10}" y="{py(gy) + 4:.1f}" text-anchor="end" '
            f'font-family="\'IBM Plex Mono\', ui-monospace, monospace" font-size="11.5" '
            f'fill="rgba(30,36,48,0.6)">{gy}</text>'
        )
    parts.append(
        f'<text x="{PAD["l"] + plot_w / 2:.1f}" y="{FIG_H - 14}" text-anchor="middle" '
        f'font-family="\'Source Serif 4\', Georgia, serif" font-size="14" '
        f'fill="rgba(30,36,48,0.85)">Nitrogen rate (kg ha⁻¹)</text>'
    )
    parts.append(
        f'<text x="18" y="{PAD["t"] + plot_h / 2:.1f}" text-anchor="middle" '
        f'transform="rotate(-90 18 {PAD["t"] + plot_h / 2:.1f})" '
        f'font-family="\'Source Serif 4\', Georgia, serif" font-size="14" '
        f'fill="rgba(30,36,48,0.85)">Grain yield (t ha⁻¹)</text>'
    )
    if highlight_outliers:
        parts.append(
            f'<text x="{px(200) - 16:.1f}" y="{py(1.94) - 2:.1f}" text-anchor="end" '
            f'font-family="\'IBM Plex Mono\', ui-monospace, monospace" font-size="11" '
            f'fill="{GOLD}">2 waterlogged plots</text>'
        )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


# --- tables -----------------------------------------------------------------


def anova_rows(fit: Rcbd) -> list[list[str]]:
    return [
        [
            "block",
            str(fit.df_block),
            fmt(fit.ss_block),
            fmt(fit.ms_block, 3),
            fmt(fit.f_block, 2),
            fmt_p(fit.p_block),
        ],
        [
            "n_rate",
            str(fit.df_treat),
            fmt(fit.ss_treat),
            fmt(fit.ms_treat, 3),
            fmt(fit.f_treat, 2),
            fmt_p(fit.p_treat),
        ],
        ["Residuals", str(fit.df_resid), fmt(fit.ss_resid), fmt(fit.ms_resid, 3), "", ""],
    ]


def table_kable(fit: Rcbd) -> str:
    """The shape `knitr::kable(format = "html")` emits."""
    head = ["Term", "df", "Sum Sq", "Mean Sq", "F value", "Pr(&gt;F)"]
    out = ['<table class="rtg-table rtg-table--kable">', "<thead><tr>"]
    for i, h in enumerate(head):
        out.append(f'<th style="text-align:{"left" if i == 0 else "right"}">{h}</th>')
    out.append("</tr></thead><tbody>")
    for row in anova_rows(fit):
        out.append("<tr>")
        for i, cell in enumerate(row):
            align = "left" if i == 0 else "right"
            out.append(f'<td style="text-align:{align}">{cell}</td>')
        out.append("</tr>")
    out.append("</tbody></table>")
    return "\n".join(out) + "\n"


def table_gt(fit: Rcbd) -> str:
    """The shape `gt::as_raw_html()` emits, restyled to the site's palette."""
    out = [
        '<div class="rtg-gt">',
        '<div class="rtg-gt__title">Analysis of variance for grain yield</div>',
        '<div class="rtg-gt__subtitle">Randomised complete block design; '
        "nitrogen rate as a five-level factor</div>",
        '<table class="rtg-table rtg-table--gt">',
        "<thead><tr>",
        '<th style="text-align:left">Term</th>',
        '<th style="text-align:right">df</th>',
        '<th style="text-align:right">Sum of squares</th>',
        '<th style="text-align:right">Mean square</th>',
        '<th style="text-align:right">F</th>',
        '<th style="text-align:right">p</th>',
        "</tr></thead><tbody>",
    ]
    for row in anova_rows(fit):
        out.append("<tr>")
        for i, cell in enumerate(row):
            align = "left" if i == 0 else "right"
            out.append(f'<td style="text-align:{align}">{cell}</td>')
        out.append("</tr>")
    out += [
        "</tbody>",
        f'<tfoot><tr><td colspan="6">n = {fit.n} plots. '
        f"R² = {fmt(fit.r2, 3)}. Source: data/processed/trials.csv</td></tr></tfoot>",
        "</table>",
        "</div>",
    ]
    return "\n".join(out) + "\n"


def table_modelsummary(rows: list[dict], fit: Rcbd) -> str:
    """The shape `modelsummary::modelsummary(..., coef_omit = "block")` emits:
    treatment effects only, with and without the blocking factor."""
    beta_nb, sse_nb, r2_nb, aic_nb = fit_no_block(rows)
    n = fit.n
    rates = fit.rates

    # standard errors for both fits
    def se_of(terms: list[str]) -> list[float]:
        X = design(rows, terms)
        p = len(X[0])
        xtx = [[sum(r[i] * r[j] for r in X) for j in range(p)] for i in range(p)]
        # invert by solving against identity columns
        inv_diag = []
        for i in range(p):
            e = [1.0 if k == i else 0.0 for k in range(p)]
            inv_diag.append(solve([row[:] for row in xtx], e)[i])
        y = [r["yield"] for r in rows]
        _, sse = ols(X, y)
        sigma2 = sse / (n - p)
        return [math.sqrt(sigma2 * v) for v in inv_diag]

    se_nb = se_of(["1", "n_rate_f"])
    se_b = se_of(["1", "block", "n_rate_f"])

    # coefficient order: no-block = [int, rates...]; block = [int, blk2..4, rates...]
    coef_nb = [(0, beta_nb[0], se_nb[0])] + [
        (i + 1, beta_nb[i + 1], se_nb[i + 1]) for i in range(len(rates) - 1)
    ]
    off = 1 + fit.df_block
    coef_b = [(0, fit.coefs[0], se_b[0])] + [
        (i + 1, fit.coefs[off + i], se_b[off + i]) for i in range(len(rates) - 1)
    ]

    labels = ["(Intercept)"] + [f"n_rate = {v}" for v in rates[1:]]

    def cell(est: float, se: float) -> str:
        return f"{fmt(est, 3)}<br /><span class='rtg-se'>({fmt(se, 3)})</span>"

    out = [
        '<table class="rtg-table rtg-table--ms">',
        "<thead><tr>",
        '<th style="text-align:left"></th>',
        '<th style="text-align:right">N rate</th>',
        '<th style="text-align:right">N rate + block</th>',
        "</tr></thead><tbody>",
    ]
    for i, label in enumerate(labels):
        out += [
            "<tr>",
            f'<td style="text-align:left">{label}</td>',
            f'<td style="text-align:right">{cell(coef_nb[i][1], coef_nb[i][2])}</td>',
            f'<td style="text-align:right">{cell(coef_b[i][1], coef_b[i][2])}</td>',
            "</tr>",
        ]
    out += [
        "</tbody><tfoot>",
        f'<tr><td style="text-align:left">Num.Obs.</td>'
        f'<td style="text-align:right">{n}</td>'
        f'<td style="text-align:right">{n}</td></tr>',
        f'<tr><td style="text-align:left">R2</td>'
        f'<td style="text-align:right">{fmt(r2_nb, 3)}</td>'
        f'<td style="text-align:right">{fmt(fit.r2, 3)}</td></tr>',
        f'<tr><td style="text-align:left">AIC</td>'
        f'<td style="text-align:right">{fmt(aic_nb, 1)}</td>'
        f'<td style="text-align:right">{fmt(fit.aic, 1)}</td></tr>',
        f'<tr><td style="text-align:left">RMSE</td>'
        f'<td style="text-align:right">{fmt(math.sqrt(sse_nb / n), 2)}</td>'
        f'<td style="text-align:right">{fmt(fit.rmse, 2)}</td></tr>',
        "</tfoot></table>",
    ]
    return "\n".join(out) + "\n"


# --- console transcripts ----------------------------------------------------


def console_head(rows: list[dict]) -> str:
    lines = ["  plot_id block n_rate yield"]
    for i, r in enumerate(rows[:6], start=1):
        lines.append(
            f"{i:>2}    {r['plot_id']}     {r['block']}      "
            f"{r['n_rate']:>3}  {r['yield']:>5.2f}"
        )
    return "\n".join(lines) + "\n"


def console_seed_runs(fit: Rcbd) -> str:
    return (
        "> set.seed(42); mean(replicate(1000, mean(sample(trials$yield, 50, TRUE))))\n"
        f"[1] {fmt(fit.mean_yield, 6)}\n"
        "\n"
        "> set.seed(42); mean(replicate(1000, mean(sample(trials$yield, 50, TRUE))))\n"
        f"[1] {fmt(fit.mean_yield, 6)}\n"
        "\n"
        "# identical. Without set.seed(), the second run differs in the 3rd decimal\n"
        "# and every number you quoted in the text is quietly wrong.\n"
    )


SESSION_INFO_PLACEHOLDER = """\
─ Session info ───────────────────────────────────────────────────
 setting  value
 version  R version 4.4.2 (2024-10-31)
 os       Ubuntu 24.04.1 LTS
 system   x86_64, linux-gnu
 language (EN)
 date     (populated by CI)

─ Packages ───────────────────────────────────────────────────────
 package      * version  date (UTC)  lib  source
 broom          (CI)                      CRAN
 ggplot2      * (CI)                      CRAN
 gt             (CI)                      CRAN
 here         * (CI)                      CRAN
 modelsummary   (CI)                      CRAN
 svglite        (CI)                      CRAN

 [placeholder: the authoritative transcript is captured by the R
  pipeline in CI via sessioninfo::session_info()]
"""


def stats_for(fit: Rcbd) -> dict:
    return {
        "n": fit.n,
        "mean_yield": round(fit.mean_yield, 1),
        "mean_yield_2dp": round(fit.mean_yield, 2),
        "sd_yield": round(fit.sd_yield, 2),
        "df_block": fit.df_block,
        "df_treatment": fit.df_treat,
        "df_resid": fit.df_resid,
        "f_stat": round(fit.f_treat, 1),
        "p_value": fmt_p(fit.p_treat),
        "f_block": round(fit.f_block, 2),
        "p_block": fmt_p(fit.p_block),
        "f_stat_2dp": round(fit.f_treat, 2),
        "partial_eta2": round(fit.ss_treat / (fit.ss_treat + fit.ss_resid), 2),
        "r2": round(fit.r2, 3),
        "adj_r2": round(1 - (1 - fit.r2) * (fit.n - 1) / fit.df_resid, 3),
        "rmse": round(fit.rmse, 2),
        "mean_yield_kg": round(fit.mean_yield * 1000),
        "rate_min": min(fit.rates),
        "rate_max": max(fit.rates),
        "treatment_means": {str(k): round(v, 2) for k, v in fit.group_mean.items()},
    }


def build(out_dir: Path) -> None:
    rows = load_rows()
    clean = [r for r in rows if r["plot_id"] not in {o["plot_id"] for o in OUTLIERS}]
    fertilised = [r for r in rows if r["n_rate"] > 0]
    fit_all = Rcbd(rows)
    fit_clean = Rcbd(clean)
    fit_fertilised = Rcbd(fertilised)
    both = [r for r in clean if r["n_rate"] > 0]
    fit_both = Rcbd(both)

    figures = out_dir / "figures"
    tables = out_dir / "tables"
    console = out_dir / "console"
    for d in (figures, tables, console):
        d.mkdir(parents=True, exist_ok=True)

    (figures / "fig-yield.svg").write_text(
        svg_figure(fit_all, highlight_outliers=True), encoding="utf-8"
    )
    (figures / "fig-yield-clean.svg").write_text(
        svg_figure(fit_clean, highlight_outliers=False), encoding="utf-8"
    )
    (figures / "fig-yield-fertilised.svg").write_text(
        svg_figure(fit_fertilised, highlight_outliers=True), encoding="utf-8"
    )
    (figures / "fig-yield-both.svg").write_text(
        svg_figure(fit_both, highlight_outliers=False), encoding="utf-8"
    )
    (figures / "fig-yield-accent.svg").write_text(
        svg_figure(fit_all, highlight_outliers=True, accent=ALT_ACCENT), encoding="utf-8"
    )

    (tables / "tbl-anova.html").write_text(table_kable(fit_all), encoding="utf-8")
    (tables / "tbl-anova-clean.html").write_text(
        table_kable(fit_clean), encoding="utf-8"
    )
    (tables / "tbl-anova-fertilised.html").write_text(
        table_kable(fit_fertilised), encoding="utf-8"
    )
    (tables / "tbl-anova-both.html").write_text(table_kable(fit_both), encoding="utf-8")
    (tables / "tbl-anova-gt.html").write_text(table_gt(fit_all), encoding="utf-8")
    (tables / "tbl-models.html").write_text(
        table_modelsummary(rows, fit_all), encoding="utf-8"
    )

    (console / "head-trials.txt").write_text(console_head(rows), encoding="utf-8")
    (console / "seed-runs.txt").write_text(console_seed_runs(fit_all), encoding="utf-8")
    (console / "session-info.txt").write_text(
        SESSION_INFO_PLACEHOLDER, encoding="utf-8"
    )

    all_stats = stats_for(fit_all)
    clean_stats = stats_for(fit_clean)
    clean_stats["n_excluded"] = len(OUTLIERS)
    fertilised_stats = stats_for(fit_fertilised)
    fertilised_stats["n_excluded"] = len(rows) - len(fertilised)
    both_stats = stats_for(fit_both)
    both_stats["n_excluded"] = len(rows) - len(both)

    stats = {
        "_note": (
            "Placeholder values from tools/mirror_placeholders.py. CI overwrites "
            "this file with the authoritative output of the R pipeline."
        ),
        "provenance": {
            "source": "mirror_placeholders.py",
            "authoritative": False,
            "dataset": "data/raw/trials.csv",
            "seed": SEED,
            "model": "yield ~ block + factor(n_rate)",
        },
        "all": all_stats,
        "clean": clean_stats,
        "fertilised": fertilised_stats,
        "both": both_stats,
        "n_rates": N_RATES,
    }
    (out_dir / "stats.json").write_text(
        json.dumps(stats, indent=2) + "\n", encoding="utf-8"
    )

    csv_lines = ["plot_id,block,n_rate,yield,note"]
    for r in rows[:5]:
        csv_lines.append(
            f"{r['plot_id']},{r['block']},{r['n_rate']},{r['yield']},{r['note']}"
        )
    csv_lines.append("...")
    for r in rows:
        if r["note"]:
            csv_lines.append(
                f"{r['plot_id']},{r['block']},{r['n_rate']},{r['yield']},{r['note']}"
            )
    (out_dir / "raw-excerpt.csv").write_text(
        "\n".join(csv_lines) + "\n", encoding="utf-8"
    )

    print(f"wrote placeholder artifacts to {out_dir}")
    print(
        f"  all:   n={fit_all.n}  block df={fit_all.df_block} F={fit_all.f_block:.2f} "
        f"p={fit_all.p_block:.3f} | n_rate df={fit_all.df_treat} "
        f"F={fit_all.f_treat:.1f} p={fmt_p(fit_all.p_treat)} | resid df={fit_all.df_resid} "
        f"| R2={fit_all.r2:.3f}"
    )
    print(
        f"  clean: n={fit_clean.n}  n_rate F={fit_clean.f_treat:.1f} "
        f"resid df={fit_clean.df_resid} R2={fit_clean.r2:.3f}"
    )
    print(
        "  treatment means: "
        + ", ".join(f"{k}:{v:.2f}" for k, v in sorted(fit_all.group_mean.items()))
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--out",
        default=str(Path(__file__).resolve().parents[2] / "guide" / "src" / "generated"),
        help="directory to write artifacts into",
    )
    args = ap.parse_args()
    build(Path(args.out))
