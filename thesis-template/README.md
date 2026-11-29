# Your Magic Thesis starter

This folder is a complete, working thesis. It has raw data, a short analysis
in R, chapters whose numbers come from that analysis, a bibliography and an
appendix that records the software used. It builds as it is, so you can see
it work before you change anything, and then make it yours one piece at a
time.

The full guide, with screenshots and explanations of every part, is at
<https://ibaltz.github.io/magic_thesis/>.

## Getting started

You need R (4.3 or newer), RStudio and Quarto installed. The guide's
installation chapter walks through each one.

1. **Open the project.** Double-click `thesis.Rproj`. RStudio opens with this
   folder as its working folder. From now on, always open your thesis this
   way.
2. **Install what the thesis needs.** In RStudio, open `setup.R` and click
   **Source** (top right of the editor pane). It installs any missing R
   packages and finishes with a short checklist. Everything should show ✓.
3. **Build the thesis.** Open `chapters/03-results.qmd` and click **Render**.
   The analysis runs first, automatically, and the finished chapter appears in
   RStudio's Viewer pane. To build the whole book at once, type
   `quarto render --to html` in RStudio's **Terminal** tab (or `--to docx`
   for Word; `--to pdf` needs TinyTeX, see the guide's installation chapter).

If all three steps worked, your computer is fully set up. Anything that goes
wrong from here on is caused by a change you made, which makes it much easier
to find.

## See it update itself

Open `R/00-clean-data.R`. At the top you will find two switches:

```r
exclude_waterlogged <- FALSE  # TRUE drops the two storm-damaged plots
fertilised_only     <- FALSE  # TRUE analyses only plots that got nitrogen
```

Change one of them to `TRUE`, save, and click Render again on
`chapters/03-results.qmd`. The number of plots, the F statistic, its degrees
of freedom, the p-value, R² and the figure all change together, because they
are all computed from the same data each time you render. Render updates the
chapter you are looking at; to update every chapter, type
`quarto render --to html` in the Terminal. Nothing was copied, so nothing can be left behind.
The guide's practice chapter has more exercises like this one.

## What is in this folder

```
├── thesis.Rproj             # double-click to open the project
├── setup.R                  # installs what the thesis needs, once
├── _quarto.yml              # title, author, chapter order, output formats
├── index.qmd                # preface
├── chapters/
│   ├── 01-introduction.qmd
│   ├── 02-methods.qmd
│   ├── 03-results.qmd       # figures, tables and statistics, computed when you render
│   ├── 04-discussion.qmd
│   ├── references.qmd
│   └── A1-session-info.qmd  # which software produced this document
├── R/
│   ├── functions.R          # the figure style and small helpers
│   ├── 00-clean-data.R      # your choices, then raw data -> processed data
│   └── 01-fit-models.R      # fits the model and saves it for the chapters
├── data/
│   ├── raw/trials.csv       # the original data: read, never changed
│   └── processed/           # made by the scripts, safe to delete
├── references.bib           # your bibliography, exported from Zotero
├── DEPENDENCIES             # the R packages this thesis needs
└── run-all.R                # the analysis steps, in order
```

You never need to run `run-all.R` yourself: every chapter checks whether the
analysis is out of date and runs it when needed.

## Making it yours

- Put your own data in `data/raw/` and adapt `R/00-clean-data.R` to read it.
- Change the model in `R/01-fit-models.R`.
- Write your chapters in `chapters/` and list them in `_quarto.yml`, where you
  also set your title and name.
- Replace `references.bib` with the file Zotero exports for you.

## About the example data

`data/raw/trials.csv` is **simulated**, not measured. It is a winter wheat
nitrogen trial with five nitrogen rates in four blocks, 240 plots in all
(about 12 plots per rate in each block), with grain yields in t/ha at 85% dry
matter. The yields rise to a plateau at 150 kg/ha of nitrogen. Two plots
(`P118` and `P203`) carry the note `waterlogged after storm` and have very
low yields: they are what the `exclude_waterlogged` switch leaves out.

The analysis is a randomised complete block ANOVA, `yield ~ block +
factor(n_rate)`, so nitrogen rate has 4 degrees of freedom (five levels) and
blocks have 3.
