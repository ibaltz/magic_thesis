# About this guide

This guide gives you a complete, battle-tested workflow for writing a reproducible MSc or PhD thesis — or any long research document — using four free tools: **R**, **Git**, **Quarto**, and **Zotero**.

By the end, you will have:

- One project folder that contains your entire thesis: data, code, text, and references.
- A thesis that **rebuilds itself** — every figure, table, and statistic regenerated from raw data with a single command.
- Full version history, so no file is ever called `thesis_final_v3_REALLY_FINAL.docx` again.
- A citation pipeline where adding a reference takes one keystroke, and your bibliography formats itself for any journal or university style.
- Templates you can copy and paste to skip hours of configuration.

**Who this is for.** Graduate students and researchers who analyse data in R (or are willing to). You do not need prior experience with Git, Quarto, or the command line — every step is shown. If you already use some of these tools, skip to the chapters you need; each is self-contained.

**How to use it.** Read chapters 1–3 in order and do the setup once. Chapters 4–8 each cover one tool in the depth you actually need — no more. Chapter 9 handles the awkward reality of supervisors who want Word documents. Chapter 10 ties everything into a daily routine, and the appendices are copy-paste templates you will return to for years.

A note on versions: the commands in this guide were tested with R ≥ 4.3, Quarto ≥ 1.4, Git ≥ 2.40, and Zotero ≥ 7. Small version differences rarely matter; where they do, it is flagged.

# Chapter 1 — Why bother? The case for a reproducible thesis

Here is the scenario this guide exists to prevent.

It is three weeks before submission. Your supervisor asks you to exclude two outlier plots from the dataset and rerun everything. In a conventional workflow, this means: redo the analysis, re-export nine figures, re-paste them into Word, retype four tables, hunt through 180 pages for every sentence that quotes a mean or a p-value, and update each one by hand. You will miss at least one. Reviewers are good at finding the one you missed.

In a reproducible workflow, the same request means: change one line of code, type `quarto render`, and make coffee while your thesis rebuilds itself — every figure, table, and in-text number updated, guaranteed consistent with the data.

That is the practical argument. There are three more:

**Your future self is your most important collaborator.** Nine months pass between "I finished chapter 3's analysis" and "reviewer 2 wants a robustness check on chapter 3." The you of next year remembers nothing. A reproducible project is a letter to that person.

**Errors become visible and fixable.** When numbers are copy-pasted, an error is frozen into the document. When numbers are computed at render time, fixing the source fixes every occurrence.

**It compounds.** The same skills produce reproducible journal articles, reports, and slides. Employers in data-heavy fields increasingly treat Git and literate programming as baseline competence. The thesis is your training ground with a built-in deadline.

## The four tools and the one sentence that explains each

| Tool | What it does in this workflow |
|---|---|
| **R** | Runs your analysis and draws your figures. |
| **Git** | Records every version of every file, forever, with your notes on what changed. |
| **Quarto** | Turns plain-text files containing your writing *and* your R code into a finished PDF or Word thesis. |
| **Zotero** | Stores your references and hands them to Quarto so citations and the bibliography format themselves. |

The core idea gluing them together is **literate programming**: your thesis source is a plain-text file in which prose and code live side by side. The document you submit is *generated* from that source. Nothing is pasted; everything is computed.

## What reproducible does *not* mean

You do not need to publish your data, master the command line, or automate literally everything on day one. The standard this guide targets is modest and achievable: **someone with your project folder and one command can regenerate your thesis exactly.** That "someone" is usually you, in eleven months, in a mild panic. Everything else is bonus.

# Chapter 2 — Installing the toolkit (one hour, once)

Install in this order. Everything is free and runs on Windows, macOS, and Linux.

## 2.1 R and an editor

1. **R** — download from [cran.r-project.org](https://cran.r-project.org). Accept defaults.
2. **RStudio Desktop** — from [posit.co/download/rstudio-desktop](https://posit.co/download/rstudio-desktop/). RStudio has the smoothest Quarto integration and is assumed in this guide. (Positron and VS Code also work well; the workflow is identical.)

Open RStudio once so it detects your R installation.

## 2.2 Quarto

Download from [quarto.org/docs/get-started](https://quarto.org/docs/get-started/) and install. Verify it: open RStudio, click the **Terminal** tab (next to Console), and type:

```bash
quarto --version
```

If a version number appears, you are done. Then install the LaTeX engine Quarto uses to build PDFs — in that same terminal:

```bash
quarto install tinytex
```

This installs TinyTeX, a small (~150 MB) LaTeX distribution that Quarto manages for you. You never interact with LaTeX directly unless you want to.

## 2.3 Git

- **Windows:** install from [git-scm.com](https://git-scm.com). Accept defaults (yes, all fifteen screens of them).
- **macOS:** in Terminal, type `git --version`; if missing, macOS offers to install it.
- **Linux:** `sudo apt install git` or your distribution's equivalent.

Then introduce yourself to Git. In the RStudio Terminal:

```bash
git config --global user.name "Your Name"
git config --global user.email "you@university.edu"
git config --global init.defaultBranch main
```

Use the same email you will use for GitHub (next step).

## 2.4 GitHub account

Create a free account at [github.com](https://github.com). Students get free private repositories, and the GitHub Student Developer Pack adds extras. Your thesis will live in a **private** repository — nobody sees it unless you invite them.

The cleanest way to connect RStudio to GitHub is the `usethis` package. In the R Console:

```r
install.packages("usethis")
usethis::create_github_token()   # opens browser; create token, copy it
gitcreds::gitcreds_set()          # paste the token when asked
```

That token is a password RStudio uses on your behalf. You do this once per computer.

## 2.5 Zotero + two plugins

1. **Zotero** from [zotero.org](https://www.zotero.org). Install the desktop app *and* the browser connector (the site offers both).
2. **Better BibTeX (BBT)** plugin — download the `.xpi` file from [retorque.re/zotero-better-bibtex](https://retorque.re/zotero-better-bibtex/), then in Zotero: *Tools → Plugins → gear icon → Install Plugin From File*. BBT is the bridge between Zotero and Quarto; Chapter 7 configures it.

## 2.6 Smoke test

In RStudio: *File → New File → Quarto Document*, keep defaults, save it anywhere as `test.qmd`, and click **Render**. If a document opens in the viewer, your toolkit works. Delete the test file and move on.


# Chapter 3 — One folder to rule them all: project structure

Almost every reproducibility failure traces back to scattered files: data on a USB stick, scripts in `Downloads`, the thesis on OneDrive, figures emailed to yourself. The fix is a single, predictable project folder.

## 3.1 The structure

Create this once (Chapter 6 shows the fast way with a Quarto template):

```text
thesis/
├── _quarto.yml          # book configuration (Chapter 6)
├── index.qmd            # title page / preface
├── chapters/
│   ├── 01-introduction.qmd
│   ├── 02-methods.qmd
│   ├── 03-results.qmd
│   └── 04-discussion.qmd
├── R/
│   ├── functions.R      # reusable functions
│   └── 00-clean-data.R  # scripts that build processed data
├── data/
│   ├── raw/             # original data. READ-ONLY. NEVER EDITED.
│   └── processed/       # everything derived by code from raw/
├── figures/             # only figures NOT generated by code (photos, diagrams)
├── references.bib       # auto-exported by Zotero (Chapter 7)
├── apa.csl              # citation style file (Chapter 7)
├── .gitignore
└── README.md            # 10 lines: what this is, how to rebuild it
```

## 3.2 The three rules that make it work

**Rule 1 — raw data is sacred.** Files in `data/raw/` are never opened and saved, never "fixed" in Excel, never renamed. Every correction happens in code (`R/00-clean-data.R`), which writes its output to `data/processed/`. If a raw file is wrong, the code that fixes it *is the documentation* of what was wrong.

**Rule 2 — all paths are relative and project-rooted.** `C:/Users/ioannis/Desktop/thesis/data/file.csv` works on exactly one computer. Use the `here` package instead:

```r
install.packages("here")
library(here)
d <- read.csv(here("data", "processed", "trials.csv"))
```

`here()` finds the project root automatically, so code works on any machine, including future-you's new laptop.

**Rule 3 — outputs are disposable.** Anything in `data/processed/`, plus every rendered figure, table, and the thesis PDF itself, can be deleted and regenerated. If deleting a file would scare you, either it belongs in `data/raw/` or it should be produced by code.

## 3.3 Freeze your packages with renv

Your analysis depends on specific package versions. `renv` records them:

```r
install.packages("renv")
renv::init()        # once, at project start
renv::snapshot()    # whenever you add/update packages
```

This creates `renv.lock`, a manifest of every package and version. On a new machine, `renv::restore()` reinstalls the exact set. Commit `renv.lock` to Git; it is the difference between "works on my machine" and works.

# Chapter 4 — Git for people who write theses, not software

Git has a reputation for complexity because most tutorials teach team workflows. Writing a thesis alone, you need about six commands and one habit. This chapter teaches exactly that.

## 4.1 The mental model

Git is a **save-point system**. A *commit* is a snapshot of your whole project plus a one-line note. The *repository* is the complete history of snapshots, stored invisibly in a `.git` subfolder. GitHub is an off-site copy of that history — your backup and your fire insurance.

You will do three things: **commit** (save a snapshot), **push** (sync to GitHub), and occasionally **look back**.

## 4.2 Starting the repository

In RStudio with your thesis project open, R Console:

```r
usethis::use_git()       # turns the folder into a repository
usethis::use_github(private = TRUE)   # creates the private GitHub copy
```

Two commands. Done. A **Git** tab appears in RStudio's top-right pane — you can do everything from there and never touch the terminal, though the terminal equivalents are shown below for reference.

## 4.3 The `.gitignore`

Some files should not be tracked: rendered outputs, temp files, and — depending on confidentiality — your data. Replace the generated `.gitignore` with the template in Appendix B. The key decision: **if your data is sensitive** (patient records, unpublished company data), add `data/` to `.gitignore` so it never leaves your machine, and back it up separately through your university's approved storage. If your data is small and unrestricted, tracking it in Git is the simplest option.

## 4.4 The daily habit

At every natural pause — end of a writing session, analysis milestone, before any risky change:

1. Git tab → tick the changed files ("stage" them).
2. Click **Commit**, write a message, commit.
3. Click **Push** (green up-arrow).

Or in the terminal:

```bash
git add -A
git commit -m "Add mixed model for trial 2; fix outlier filter"
git push
```

**Write messages your future self can search.** "stuff", "changes", and "asdf" are useless. "Rewrite methods §2.3 after supervisor comments" is a bookmark. A good test: the message should complete the sentence *"If applied, this commit will…"*

Commit at least daily when working; push every time you commit. Total overhead: about 40 seconds per day.

## 4.5 Milestones: tagging submitted versions

The day you send a draft to your supervisor or submit to the committee, tag it:

```bash
git tag -a draft-supervisor-2026-09 -m "Draft sent to supervisor"
git push --tags
```

Months later, "which exact version did the committee read?" has a precise answer:

```bash
git diff draft-supervisor-2026-09 -- chapters/03-results.qmd
```

shows every change to your results chapter since that draft.

## 4.6 Looking back and undoing

- **See history:** Git tab → clock icon, or `git log --oneline`.
- **Recover an old version of one file:** `git checkout <commit-id> -- chapters/02-methods.qmd` brings that version into your folder (commit afterwards to keep it).
- **Discard uncommitted mess:** right-click the file in the Git tab → *Revert*, or `git restore <file>`.

That is 95% of solo-researcher Git. Branches, merges, and pull requests are genuinely useful in teams; for a solo thesis they are optional extras, not requirements. If you never create a branch, your workflow is still fully reproducible.

# Chapter 5 — Quarto fundamentals: prose and code in one file

A Quarto file (`.qmd`) is plain text with three ingredients: a YAML header, Markdown prose, and executable code chunks.

## 5.1 Anatomy of a `.qmd`

````markdown
---
title: "Chapter 3: Results"
---

## Yield response to nitrogen

Grain yield increased with nitrogen rate up to 150 kg/ha
(@fig-yield), consistent with @vankeulen1986.

```{r}
#| label: fig-yield
#| fig-cap: "Grain yield response to nitrogen rate."
#| echo: false
library(ggplot2)
ggplot(trials, aes(n_rate, yield)) +
  geom_point() + geom_smooth(method = "lm")
```
````

Render it and you get a document where the figure is *drawn at build time* from data. Change the data, re-render, the figure updates.

## 5.2 Markdown in 90 seconds

```markdown
## A heading            (##  = level 2, ### = level 3 …)
*italics*  **bold**  `code`
- a bullet list item
1. a numbered item
[link text](https://example.com)
> a block quote
```

That covers most of a thesis. Equations use LaTeX math between dollar signs: `$y = \beta_0 + \beta_1 x$` inline, or `$$ ... $$` for display equations.

## 5.3 Code chunks and their options

Chunk options start with `#|` on the first lines of a chunk. The ones that matter for a thesis:

```r
#| label: fig-yield        # unique name; prefix fig- / tbl- enables cross-refs
#| fig-cap: "Caption text"  # figure caption
#| echo: false              # hide the code, show only output
#| warning: false           # suppress package warnings
#| cache: true              # skip re-running if the chunk hasn't changed
```

Set thesis-wide defaults once in `_quarto.yml` (Chapter 6) — e.g. `echo: false` everywhere, because thesis readers want results, not code.

## 5.4 Inline code: the end of copy-pasted numbers

This is the single highest-value feature in the entire workflow. In your prose:

```markdown
Mean yield was `{r} round(mean(trials$yield), 1)` t/ha
(n = `{r} nrow(trials)`).
```

renders as "Mean yield was 8.3 t/ha (n = 240)." When the data changes, the sentence changes. Every statistic in your thesis should be inline code or chunk output. If you find yourself typing a number that R computed, stop and inline it.

For heavily-used values, compute once in a chunk, then reference:

```r
m1_p <- broom::tidy(model1) |> dplyr::filter(term == "n_rate") |> dplyr::pull(p.value)
```

then write `` `{r} scales::pvalue(m1_p)` `` in the text.

## 5.5 Cross-references

Label things with the right prefix, then reference with `@`:

| Element | Label | Reference in text |
|---|---|---|
| Figure | `#| label: fig-yield` | `@fig-yield` → "Figure 3.2" |
| Table | `#| label: tbl-anova` | `@tbl-anova` → "Table 3.1" |
| Section | `## Methods {#sec-methods}` | `@sec-methods` → "Section 2.1" |
| Equation | `$$...$$ {#eq-model}` | `@eq-model` → "Equation 1" |

Numbering is automatic and renumbers itself when you reorder chapters. You will never again renumber forty figure references by hand at 02:00.

## 5.6 Tables that update themselves

Never type a results table. Generate it:

```r
#| label: tbl-anova
#| tbl-cap: "ANOVA for grain yield."
model |> broom::tidy() |> knitr::kable(digits = 3)
```

For publication-grade tables, the `gt` package offers fine control, and `modelsummary::modelsummary()` produces regression tables from fitted models in one line. All render correctly to PDF and Word.


# Chapter 6 — Your thesis as a Quarto book

A thesis is too long for one file. Quarto's **book** format stitches chapter files into one document with a table of contents, consistent numbering, and one bibliography.

## 6.1 Create the skeleton

In the RStudio Terminal, from the parent folder where you want the project:

```bash
quarto create project book thesis
```

or in RStudio: *File → New Project → New Directory → Quarto Book*. You get a working example immediately — render it before touching anything, so you know your baseline works.

## 6.2 `_quarto.yml`: the control panel

This one file configures the entire thesis. A complete, annotated version is in Appendix C; the essential parts:

```yaml
project:
  type: book

book:
  title: "Nitrogen dynamics in potato cropping systems"
  author: "Your Name"
  date: today
  chapters:
    - index.qmd
    - chapters/01-introduction.qmd
    - chapters/02-methods.qmd
    - chapters/03-results.qmd
    - chapters/04-discussion.qmd
    - references.qmd

bibliography: references.bib
csl: apa.csl

execute:
  echo: false        # thesis readers see results, not code
  warning: false
  freeze: auto       # only re-run chapters whose code changed

format:
  pdf:
    documentclass: scrbook
    toc: true
    number-sections: true
    papersize: a4
    geometry:
      - margin=25mm
  docx:
    toc: true
    number-sections: true
```

Two settings deserve emphasis:

- **`freeze: auto`** caches chapter results and re-executes only chapters whose code changed. Without it, rendering re-runs every model in the thesis each time you fix a comma; with it, a text-only edit renders in seconds.
- **Both `pdf` and `docx` formats** are declared from day one, because Chapter 9 (supervisors) depends on the Word route always working. Render a specific format with `quarto render --to pdf` or `--to docx`.

## 6.3 Rendering

```bash
quarto render              # build everything, all formats
quarto preview             # live preview that refreshes as you save
```

`quarto preview` is the writing mode: browser on one screen, editor on the other, thesis rebuilding as you type.

## 6.4 University formatting requirements

Most universities prescribe margins, line spacing, and a title page. Strategies, in order of preference:

1. **Check for an existing template.** Search "quarto thesis template <your university>" — many exist (e.g. the `quarto-thesis` extension collection). Installing one is `quarto use template <repo>`.
2. **Adjust `_quarto.yml`.** Margins, font size, spacing, and paper size are all YAML options (`geometry`, `fontsize`, `linestretch`, `papersize`) — this covers most requirement lists.
3. **`include-in-header` for special LaTeX** (custom title pages, committee pages). Keep such LaTeX in a separate `preamble.tex` and include it from YAML, so your chapters stay clean.

Do this configuration in week one with dummy text, not in submission week.

# Chapter 7 — Zotero: citations that manage themselves

The goal: you press one key while writing, pick a paper, and Quarto formats the citation and builds the bibliography in whatever style is required. Changing citation style for a journal submission is a one-line edit.

## 7.1 Collect references into Zotero

With the browser connector installed, visiting a paper's page (journal site, Google Scholar, publisher) and clicking the Zotero icon saves full metadata and usually the PDF. Fix obviously broken metadata (mangled author names, missing years) at save time — thirty seconds now beats a broken bibliography later. Keep thesis references in a dedicated **collection** (folder) named after your project.

## 7.2 Configure Better BibTeX (once)

Better BibTeX gives every item a stable **citation key** — the ID you type in your text.

1. Zotero → *Settings → Better BibTeX*.
2. Set the citation key formula to: `auth.lower + year` (gives keys like `vankeulen1986`). Pin nothing; let BBT manage keys.
3. Right-click your thesis collection → *Export Collection* → format **Better BibTeX**, tick **Keep updated**, and save as `references.bib` in your thesis project root.

**"Keep updated" is the magic.** From now on, every reference you add in Zotero appears in `references.bib` automatically. Zotero and your thesis are permanently in sync; you never export again.

## 7.3 Cite while writing

In a `.qmd` file:

```markdown
Nitrogen losses dominate the budget [@vankeulen1986].
@haverkort2015 reported similar responses in potato.
Multiple works agree [@vankeulen1986; @haverkort2015, p. 44].
```

- `[@key]` → (Van Keulen, 1986) — parenthetical.
- `@key` → Van Keulen (1986) — narrative.
- Add page numbers or prefixes inside the brackets.

RStudio's visual editor autocompletes citations when you type `@`, searching your `.bib` file — or insert via *Insert → Citation*, which browses Zotero directly. The bibliography appears wherever you place a `references.qmd` chapter containing just a heading; Quarto appends every cited work, formatted, deduplicated, sorted.

## 7.4 Citation styles

Download the required style's `.csl` file from the [Zotero Style Repository](https://www.zotero.org/styles) (10,000+ styles: APA, Vancouver, every major journal). Save it in the project, point to it in `_quarto.yml`:

```yaml
csl: apa.csl
```

Reformatting your entire reference list for a different journal is changing that one line. This is the moment the workflow pays for itself in front of witnesses.

# Chapter 8 — Managing the analysis pipeline

The chapters so far make your *document* reproducible. This chapter makes the *analysis behind it* trustworthy.

## 8.1 Separate slow analysis from fast writing

Do not fit your four-hour Bayesian model inside a thesis chunk. Split the pipeline:

- **Scripts in `R/`** (numbered: `00-clean-data.R`, `01-fit-models.R`) do heavy computation and save results:

```r
saveRDS(model1, here("data", "processed", "model1.rds"))
```

- **Thesis chunks** load those results and present them:

```r
model1 <- readRDS(here("data", "processed", "model1.rds"))
```

Rendering stays fast; the full pipeline is still reproducible by running the numbered scripts in order. Document that order in `README.md` — or automate it with a `run-all.R` that sources each script in sequence.

When the pipeline grows complex (many interdependent steps), the `targets` package automates dependency tracking — it re-runs only what changed, like `freeze: auto` for your analysis. Adopt it when numbered scripts start feeling fragile; do not start there.

## 8.2 Randomness: set the seed

Any stochastic step (bootstrapping, MCMC, simulations, `sample()`) must be preceded by `set.seed(<any fixed number>)` so results are identical on every run. One seed at the top of each script is enough.

## 8.3 Record the computational environment

Add a final chunk to your thesis (in an appendix chapter):

```r
#| label: session-info
sessioninfo::session_info()
```

This prints R version, platform, and every loaded package with its version — the forensic record that, combined with `renv.lock`, lets anyone reconstruct your environment years later. Some examination committees now explicitly ask for this; being able to say "Appendix D, and the lockfile is in the repository" is a quiet flex.

## 8.4 The reproducibility drill

Once per month, and always before submission, run the drill:

1. Commit everything and push.
2. Clone your repository into a **fresh folder** (or better, a different computer): `git clone <url> thesis-test`.
3. `renv::restore()`, run the pipeline scripts, then `quarto render`.
4. It fails? Excellent — it failed *now*, on your schedule, not in submission week. Fix the missing file or hard-coded path, commit, repeat.

A thesis that passes the drill is genuinely reproducible, not aspirationally reproducible.


# Chapter 9 — The supervisor problem: living with Word

Your workflow is plain text; your supervisor's is Track Changes in Word. Do not fight this — route around it. Three strategies, from most to least common.

## 9.1 Strategy A: render to Word, transfer comments back manually

The default. You already declared `docx` output in `_quarto.yml`, so:

```bash
quarto render chapters/03-results.qmd --to docx
```

Send the `.docx`. Your supervisor returns it with Track Changes and comments. You then sit with the commented file on one screen and your `.qmd` on the other, applying changes to the source.

This sounds tedious. In practice it is faster than it looks — most comments are "rephrase this" and "citation?" — and it has a hidden benefit: you *consider* each suggestion instead of bulk-accepting, which produces a better thesis. Immediately after applying a round of feedback, commit: `git commit -m "Apply supervisor feedback on ch3, round 2"`. The Git history becomes a log of the supervision process — genuinely useful when a committee member asks what changed since the last version.

Make the Word output pleasant once: create a `reference.docx` with your university's fonts and heading styles (`quarto pandoc -o reference.docx --print-default-data-file reference.docx`, edit styles in Word, then point to it in YAML with `reference-doc:`). Supervisors take nicely formatted drafts more seriously; it is irrational and it is true.

## 9.2 Strategy B: PDF with annotation

If your supervisor is willing to comment on PDFs (many are, especially on tablets), send the rendered PDF and receive annotations. Same manual transfer, no Word involved.

## 9.3 Strategy C: bring them to the source (rare, wonderful)

A supervisor comfortable with GitHub can read your rendered thesis online and open issues per comment. If yours is such a person, use pull-request reviews and never look back. Do not attempt to convert an unwilling supervisor — the Word route costs you perhaps an hour per feedback round, while a workflow battle with the person grading you costs more.

**The invariant across all strategies: the `.qmd` files are the single source of truth.** Edits happen there and only there. A Word file that has been edited directly is a dead end — changes made in it must be re-typed into the source or they will silently vanish at the next render. Tell your supervisor this once, kindly: "your comments will all be applied, but the Word file itself is an output, like a printout."

# Chapter 10 — The daily workflow, assembled

Everything above compresses into a routine.

## 10.1 Starting a session (2 minutes)

1. Open the RStudio project (`.Rproj` file — always work inside the project).
2. `git pull` if you work on multiple machines; otherwise skip.
3. `quarto preview` in the terminal; arrange preview beside editor.

## 10.2 During the session

- Write prose and code in the `.qmd` files; watch the preview refresh.
- New reference needed? Browser → Zotero connector click → it is already in `references.bib` → type `@` and autocomplete.
- New number in the text? Inline code, never typed digits.
- Heavy computation? Into a numbered script in `R/`, results saved to `data/processed/`.
- About to try something risky (restructure a chapter, refactor the model)? Commit first. Git makes experiments free.

## 10.3 Ending a session (1 minute)

```bash
git add -A
git commit -m "Draft discussion §4.2; add residual diagnostics figure"
git push
```

Close the laptop. Everything — text, code, data pipeline, references, history — is in one folder, backed up off-site, and rebuildable with one command.

## 10.4 Milestone checklist (drafts, submission)

- [ ] `quarto render` completes with no errors from a clean state
- [ ] Reproducibility drill (§8.4) passes on a fresh clone
- [ ] `renv::snapshot()` is current; `renv.lock` committed
- [ ] No typed-by-hand statistics remain (search your `.qmd`s for suspicious digits)
- [ ] Every figure/table is referenced in text at least once (`@fig-`, `@tbl-`)
- [ ] Citation style `.csl` matches the requirement
- [ ] Tag the version: `git tag -a submission-2027-03 -m "Submitted to committee"` and `git push --tags`
- [ ] Archive: export the rendered PDF *and* a zip of the tagged commit to university storage

## 10.5 When things break: the five-minute triage

1. **Render fails.** Read the error from the *top* — Quarto names the file and chunk. Nine times out of ten it is a missing object (chunk order), a missing package (add to `renv`), or a typo in YAML (indentation matters).
2. **Citation renders as "@key?"** — key mismatch. Check the exact key in Zotero (BBT shows it in the item pane) against your text; confirm `references.bib` is the auto-exported one.
3. **PDF-specific LaTeX error.** Render `--to html` to check whether content or LaTeX is at fault. If HTML works, the problem is a LaTeX package or special character; the error log names it.
4. **Figure looks wrong only in PDF.** Set chunk options `fig-width`/`fig-height` explicitly; PDF and HTML have different defaults.
5. **Git refuses to push.** Almost always: pull first (`git pull --rebase`), then push.

Every problem above has been solved publicly; searching the exact error message plus "quarto" finds the answer with unreasonable reliability.

## 10.6 A closing word

None of this is about tools for their own sake. It is about spending the final month of your thesis improving arguments instead of hunting inconsistent numbers, and about ending your degree with an artifact — a fully reproducible research compendium — that demonstrates exactly the competence research and industry now hire for. Set it up in week one. Your future self, mildly panicked in submission week, sends their thanks.

# Appendix A — Cheatsheet

**Daily commands**

```bash
quarto preview               # live-preview while writing
quarto render                # full build, all formats
quarto render --to pdf       # one format only
git add -A && git commit -m "message" && git push
```

**Citations** — `[@key]` parenthetical · `@key` narrative · `[@a; @b]` multiple · `[@key, p. 44]` locator

**Cross-references** — label `fig-*` / `tbl-*` / `#sec-*` / `#eq-*` → cite with `@label`

**Inline stats** — `` `{r} round(mean(x), 1)` ``

**Key R one-liners**

```r
here::here("data","processed","f.csv")   # portable paths
renv::snapshot()                          # freeze packages
renv::restore()                           # rebuild library
set.seed(42)                              # fix randomness
sessioninfo::session_info()               # environment record
```

# Appendix B — `.gitignore` template

```text
# R
.Rproj.user/
.Rhistory
.RData
.Ruserdata

# renv library (lockfile IS tracked)
renv/library/
renv/staging/

# Quarto build artifacts
/.quarto/
_book/
*_files/
*.html

# LaTeX intermediates
*.aux
*.log
*.toc

# OS noise
.DS_Store
Thumbs.db

# UNCOMMENT if your data must not leave this machine:
# data/
```

# Appendix C — Complete `_quarto.yml` template

```yaml
project:
  type: book
  output-dir: _book

book:
  title: "Thesis title"
  author: "Your Name"
  date: today
  chapters:
    - index.qmd
    - chapters/01-introduction.qmd
    - chapters/02-methods.qmd
    - chapters/03-results.qmd
    - chapters/04-discussion.qmd
    - references.qmd
  appendices:
    - chapters/A1-supplementary.qmd
    - chapters/A2-session-info.qmd

bibliography: references.bib
csl: apa.csl

execute:
  echo: false
  warning: false
  message: false
  freeze: auto

format:
  pdf:
    documentclass: scrbook
    papersize: a4
    toc: true
    toc-depth: 2
    number-sections: true
    geometry:
      - margin=25mm
    linestretch: 1.25
    fontsize: 11pt
    include-in-header: preamble.tex   # optional; university specials
    keep-tex: true                     # useful for debugging
  docx:
    toc: true
    number-sections: true
    reference-doc: reference.docx      # optional; house style
  html:
    theme: cosmo                       # free bonus: a web version
```

# Appendix D — First-week setup checklist

- [ ] Install R, RStudio, Quarto, TinyTeX, Git, Zotero + Better BibTeX (Chapter 2)
- [ ] `git config` name/email; GitHub account; `usethis` token (Chapter 2)
- [ ] `quarto create project book thesis`; render the skeleton (Chapter 6)
- [ ] Create folder structure: `R/`, `data/raw/`, `data/processed/`, `figures/` (Chapter 3)
- [ ] `renv::init()` (Chapter 3)
- [ ] `usethis::use_git()`; `usethis::use_github(private = TRUE)`; set `.gitignore` (Chapter 4)
- [ ] BBT citation key formula; auto-export `references.bib` with *Keep updated* (Chapter 7)
- [ ] Download your `.csl` style; wire into `_quarto.yml` (Chapter 7)
- [ ] Configure university formatting with dummy text (Chapter 6)
- [ ] First commit, first push, first render — you are operational

*You made it to the end. One command to rule them all: `quarto render`.*
