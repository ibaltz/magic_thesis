# The Magic Thesis template

A complete, working Quarto book: raw data, a numbered analysis pipeline,
chapters whose numbers come from that pipeline, a bibliography and a
session-info appendix. Copy this folder, rename it after your project, replace
the data, and start writing.

## Rebuild everything

```bash
Rscript run-all.R          # clean → fit models → export artifacts
quarto render              # build the thesis (HTML + DOCX)
```

Requirements: R ≥ 4.3 and Quarto ≥ 1.4. The R packages are listed in
`DEPENDENCIES`; `Rscript -e 'install.packages(readLines("DEPENDENCIES"))'`
installs them.

## Layout

```
├── _quarto.yml              # title, authors, chapter order, output formats
├── index.qmd                # preface
├── chapters/
│   ├── 01-introduction.qmd
│   ├── 02-methods.qmd
│   ├── 03-results.qmd       # figures and tables, computed at render time
│   ├── 04-discussion.qmd
│   ├── references.qmd
│   └── A1-session-info.qmd
├── R/
│   ├── functions.R          # theme_thesis() and shared helpers
│   ├── 00-clean-data.R      # raw → processed (validates, flags outliers)
│   ├── 01-fit-models.R      # fits models, saves .rds
│   └── 02-export-site-artifacts.R   # feeds the guide's website; delete it
├── data/
│   ├── raw/trials.csv       # canonical, committed, READ-ONLY
│   └── processed/           # derived, rebuilt by run-all.R
├── tools/mirror_placeholders.py     # provenance of trials.csv (see below)
├── references.bib
├── DEPENDENCIES
└── run-all.R
```

`R/02-export-site-artifacts.R` exists only to supply this repository's website
with example outputs; it writes into `../guide/src/generated/` (override with
`SITE_GENERATED_DIR=/some/path`). Your thesis does not need it. Delete the
file and drop its line from `run-all.R`.

## About the bundled data

`data/raw/trials.csv` is **simulated**, not measured: a winter wheat
nitrogen-response trial with five N rates × 4 blocks × 12 plots per cell
(n = 240), yields in t ha⁻¹ of grain at 85% dry matter. It was generated once
by `tools/mirror_placeholders.py` (seed 42, a response rising to a plateau at
150 kg ha⁻¹, calibrated so the sample mean is 8.3 t/ha) and is committed as
canonical, read-only raw data. From there it is treated exactly as Rule 1
requires: the pipeline only ever reads it.

The analysis is a randomised complete block ANOVA, `yield ~ block +
factor(n_rate)`, so nitrogen rate carries 4 degrees of freedom (five levels)
and blocks 3. The plateau is read off the treatment means rather than imposed
by the model.

Two plots (`P118`, `P203`) carry a `waterlogged after storm` note and
anomalously low yields. They are what the guide's "exclude two outlier plots
and rerun everything" demonstration excludes.

Replace the CSV with your own and every figure, table and in-text number in
the thesis follows.

## For this repository only

The website's example outputs come from here, which is what keeps the guide
and the thesis in agreement. Two details matter if you are working on the
repository rather than on a thesis:

- **Generated** (overwritten on every build): figures, results tables,
  `stats.json`, `head(trials)`, the seed-equality demonstration,
  `session_info()`, and the raw-data excerpt.
- **Authored** (hand-written in the guide's content, because they illustrate a
  tool rather than derive from data): the git, renv and drill transcripts, the
  triage error messages, and the citation-style variants.

`tools/mirror_placeholders.py` produces stand-in artifacts with the same
shapes and, thanks to the shared CSV, the same statistics, for machines
without R. The R output overwrites them and is authoritative; check
`provenance.authoritative` in `stats.json` to see which you have.
