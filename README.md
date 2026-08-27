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
Follow the steps in order.

1. **Download the files.** Click the green **`<> Code`** button at the top of
   this page, then **Download ZIP**, and unzip it anywhere.
2. **Take the template.** Copy `thesis-template/` somewhere convenient and
   rename it after your project, e.g. `my-thesis/`. That folder is your thesis;
   nothing else in the ZIP is needed to write one.
3. **Install the toolkit** (R, RStudio, Quarto, Git, Zotero: all free, about
   one hour, once). [Chapter 2 of the guide](https://ibaltz.github.io/magic_thesis/#ch2)
   walks through every click.
4. **Open it as an RStudio project and install its packages.** In RStudio:
   *File → New Project → Existing Directory*, then select your folder. This
   creates a `.Rproj` file; from now on always open your thesis by
   double-clicking that. Then, in the R console:

   ```r
   install.packages(readLines("DEPENDENCIES"))
   ```

5. **Check that it builds before you change anything.** In RStudio's
   **Terminal** tab:

   ```bash
   quarto render
   ```

   Open `_book/index.html`. You should see the demo thesis, identical to
   [the online copy](https://ibaltz.github.io/magic_thesis/thesis/). If you do,
   your machine is fully set up and every problem from here on is your own
   writing, which is the point.
6. **Make it yours.** Put your data in `data/raw/`, write in `chapters/`,
   adapt the scripts in `R/`, and set your title in `_quarto.yml`. Delete
   `R/02-export-site-artifacts.R`; it only feeds this repository's website.

## What's in the template

```
thesis-template/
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
│   ├── 00-clean-data.R      # raw → processed: validates, flags outliers
│   └── 01-fit-models.R      # fits the models, saves them for the chapters
├── data/
│   ├── raw/                 # canonical, committed, never written to
│   └── processed/           # derived, disposable, rebuilt by run-all.R
├── references.bib           # exported from Zotero
├── DEPENDENCIES             # the R packages this thesis needs
└── run-all.R                # the whole pipeline, one command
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
- Its text as plain markdown: [`guide/guide-source.md`](guide/guide-source.md)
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
Rscript -e 'install.packages(readLines("DEPENDENCIES"))'
Rscript run-all.R    # clean → fit models → export the website's artifacts
quarto render        # the thesis itself: HTML + DOCX
```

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

## License

- **Code** (`thesis-template/`, `guide/`, workflows, tooling): [MIT](LICENSE).
- **Guide text** (`guide/src/content/`, `guide/guide-source.md`):
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Reuse it,
  translate it, teach with it; just attribute back to this repository.
