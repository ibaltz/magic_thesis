# generated/: machine-written example artifacts

Every file in this directory is **written by code in `thesis-template/`**,
not by hand. Do not edit anything here: edits are overwritten on the next
run.

Two writers exist:

| Writer | When | Authority |
|---|---|---|
| `thesis-template/R/02-export-site-artifacts.R` (R + ggplot2/gt/...) | CI, on every push; or locally with R installed | **authoritative** |
| `thesis-template/tools/mirror_placeholders.py` | any environment without R | placeholder |

Both compute from the same committed raw dataset
(`thesis-template/data/raw/trials.csv`), so their *statistics* agree (CI
checks this with `tools/check_writers_agree.py`); the renderings differ (real
ggplot2/gt output vs Python-drawn stand-ins). `stats.json ->
provenance.authoritative` tells you which build you are looking at, and the
site's footer surfaces it.

Contents:

- `figures/`: SVG figures (webfont-named text, no embedded fonts), one per
  data state the demos switch between, plus the alternative-accent figure
- `tables/`: HTML tables as emitted by kable / gt / modelsummary
- `console/`: captured console transcripts
- `stats.json`: every number the site's prose interpolates, one object per
  data state (`all`, `clean`, `fertilised`)
- `raw-excerpt.csv`: first rows + flagged rows of the raw data
