# Magic Thesis ✨

> **A thesis that rebuilds itself.** A ready-to-run project framework for an
> MSc or PhD thesis in **R · Quarto · Git · Zotero**, where every figure,
> table and statistic is regenerated from the raw data by a single command.

**🎓 A finished thesis built with it: <https://ibaltz.github.io/magic_thesis/thesis/>**<br />
**📖 The field guide that explains every part: <https://ibaltz.github.io/magic_thesis/>**

[![build](https://github.com/ibaltz/magic_thesis/actions/workflows/build.yml/badge.svg)](https://github.com/ibaltz/magic_thesis/actions/workflows/build.yml)
[![Code: MIT](https://img.shields.io/badge/code-MIT-teal.svg)](LICENSE)
[![Guide text: CC BY 4.0](https://img.shields.io/badge/guide%20text-CC%20BY%204.0-teal.svg)](https://creativecommons.org/licenses/by/4.0/)

## What this is

`thesis-template/` is a complete, working thesis: raw data, a numbered
analysis pipeline, chapters that pull their numbers from that pipeline, a
self-building bibliography, and a session-info appendix. Copy it, drop in your
own data, and you have a document that cannot disagree with its own analysis.

Change one measurement, type `quarto render`, and every figure, every table
and every number written into the sentences updates together. No copy-pasted
results, no wondering which version of Figure 3 is in the file your supervisor
has, no re-checking numbers the night before submission.

It ships with a small simulated field trial so that it builds and produces a
real thesis the moment you download it. Replacing that dataset with yours is
the first thing you do.

## Start your thesis

You do **not** need a GitHub account, Git, or programming experience to begin.

1. **Install the toolkit:** R, RStudio, Quarto and Zotero, all free.
   [The guide's installation chapter](https://ibaltz.github.io/magic_thesis/#install)
   walks through every click.
2. **Download the starter:**
   [**magic-thesis-starter.zip**](https://ibaltz.github.io/magic_thesis/magic-thesis-starter.zip).
   Unzip it anywhere and rename the folder after your project if you like.
   It contains only the thesis, nothing from this repository's website.
3. **Double-click `thesis.Rproj`,** open `setup.R` and click **Source**. It
   installs the R packages the thesis needs and ends with a checklist.
4. **Open `chapters/03-results.qmd` and click Render.** The analysis runs
   itself first. You should see the same results as
   [the online copy](https://ibaltz.github.io/magic_thesis/thesis/).
5. **Watch it update.** Change a switch at the top of `R/00-clean-data.R`
   from `FALSE` to `TRUE` and render the results chapter again: every
   statistic, the figure and the table follow.

## What's in the template

```
thesis-template/
├── thesis.Rproj             # double-click to open in RStudio
├── setup.R                  # installs the packages, prints a checklist
├── _quarto.yml              # title, authors, chapter order, output formats
├── index.qmd                # preface
├── chapters/
│   ├── 01-introduction.qmd
│   ├── 02-methods.qmd
│   ├── 03-results.qmd       # figures and tables, computed at render time
│   ├── 04-discussion.qmd
│   ├── references.qmd
│   └── A1-session-info.qmd  # exactly which software produced this document
├── R/
│   ├── functions.R          # plotting theme and shared helpers
│   ├── 00-clean-data.R      # your choices, then raw → processed
│   └── 01-fit-models.R      # fits the model, saves it for the chapters
├── data/
│   ├── raw/                 # canonical, committed, never written to
│   └── processed/           # derived, disposable, rebuilt when you render
├── references.bib           # exported from Zotero
├── DEPENDENCIES             # the R packages this thesis needs
└── run-all.R                # the analysis steps in order (runs itself)
```

The rules that make it work are conventions, not magic: raw data is read-only,
scripts are numbered so the order is obvious, results live in code rather than
in prose, and cross-references are labels rather than "Figure 3".

## The field guide

The framework is documented end to end in a companion guide covering the
toolkit setup, project structure, version control, Quarto, citations, the
analysis pipeline, and how to work with a supervisor who only wants Word
files.

- Read it: <https://ibaltz.github.io/magic_thesis/>
- Its website source: [`guide/`](guide/)

## How this repository keeps itself honest

The guide's website practises what it teaches. Every rendered output in its
examples (figures, ANOVA tables, in-text statistics like "8.3 t/ha (n = 240)")
is computed by the thesis in this repository, never typed into the page. On
every change, an automated build reruns the entire pipeline from the raw data,
refreshes those examples, re-renders the thesis, and republishes both. If the
guide and the thesis ever disagreed, the build would be lying. They cannot,
because they are the same computation.

## Rebuilding everything locally

With R (≥ 4.3) and Quarto (≥ 1.4):

```bash
cd thesis-template
Rscript run-all.R                       # clean → fit the model
Rscript R/02-export-site-artifacts.R    # the website's figures, tables, stats.json
quarto render --to html                 # the thesis itself (also --to docx;
                                        # --to pdf needs TinyTeX)
python tools/test_starter.py            # the starter builds and updates itself
python tools/build_starter.py --out magic-thesis-starter.zip
```

The export script needs more packages than the thesis does (`svglite`, `gt`,
`modelsummary`, `jsonlite`); CI installs them. The starter ZIP leaves out the
export script and `tools/`, which exist only for this repository.

The guide's website is Astro 5 + MDX, fully static:

```bash
cd guide
npm install
npm run dev          # http://localhost:4321
npm run build        # static site → guide/dist/
```

Without R, `thesis-template/tools/mirror_placeholders.py` writes stand-in
artifacts from the same committed dataset, so the website builds anywhere.
`guide/src/generated/stats.json → provenance.authoritative` records which kind
of build you are looking at, and the site footer says so.

**Generated or authored.** Every figure, table, statistic and the
`head(trials)`, seed and session-info transcripts are generated. A few
illustrations are authored by hand because they show a tool rather than
derive from data: the git and renv terminal sessions, the triage
error messages, the citation-style variants, and the figure-renumbering demo and editor
(figure numbering is worked out in the browser, as structure rather than data).

## License

- **Code** (`thesis-template/`, `guide/`, workflows, tooling): [MIT](LICENSE).
- **Guide text** (`guide/src/content/`):
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Reuse it,
  translate it, teach with it; just attribute back to this repository.
