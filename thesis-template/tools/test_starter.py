"""Acceptance test for the student starter.

Builds the starter into an empty temporary directory, exactly as a student
would receive it, and checks that it renders on the first try and that
flipping a switch in code changes the rendered thesis.

    python tools/test_starter.py            # all checks
    python tools/test_starter.py --keep     # leave the temp copy for inspection

Needs R and Quarto. R is found on PATH, or under C:/Program Files/R on Windows.
Standard library only.
"""

from __future__ import annotations

import argparse
import glob
import hashlib
import html
import itertools
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_starter  # noqa: E402

SWITCHES = ("exclude_waterlogged", "fertilised_only")
CHAPTERS = ("index", "chapters/01-introduction", "chapters/02-methods",
            "chapters/03-results", "chapters/04-discussion")
BAD_VALUES = re.compile(r"\bNA\b|\bNaN\b|numeric\(0\)|character\(0\)|integer\(0\)|<code></code>")


class CheckFailed(Exception):
    pass


def tool_env() -> dict[str, str]:
    env = dict(os.environ)
    if not shutil.which("Rscript"):
        found = sorted(glob.glob("C:/Program Files/R/R-*/bin"))
        if found:
            env["PATH"] = found[-1] + os.pathsep + env.get("PATH", "")
            env["QUARTO_R"] = found[-1]
    return env


ENV = tool_env()


def run(cmd: list[str], cwd: Path, expect_ok: bool = True) -> subprocess.CompletedProcess:
    exe = shutil.which(cmd[0], path=ENV["PATH"]) or cmd[0]
    proc = subprocess.run([exe, *cmd[1:]], cwd=cwd, env=ENV, capture_output=True,
                          text=True, encoding="utf-8", errors="replace")
    if expect_ok and proc.returncode != 0:
        tail = "\n".join((proc.stdout + proc.stderr).splitlines()[-25:])
        raise CheckFailed(f"`{' '.join(cmd)}` failed (exit {proc.returncode}):\n{tail}")
    return proc


def render(starter: Path, target: str | None = None) -> None:
    cmd = ["quarto", "render"] + ([target] if target else []) + ["--to", "html"]
    run(cmd, starter)


def page_html(starter: Path, chapter: str) -> str:
    path = starter / "_book" / f"{chapter}.html"
    if not path.exists():
        raise CheckFailed(f"{path.relative_to(starter)} was not produced")
    return path.read_text(encoding="utf-8")


def page_text(starter: Path, chapter: str) -> str:
    raw = page_html(starter, chapter)
    raw = re.sub(r"<(script|style)\b.*?</\1>", " ", raw, flags=re.S)
    text = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    text = re.sub(r"\s+", " ", text)
    # "F ( 4 , 232 )" and "n = 240" survive tag stripping with odd spacing;
    # normalise the spacing around punctuation so assertions stay readable.
    text = re.sub(r"\s*([(),=])\s*", r"\1", text)
    return text


def expect_in_results(starter: Path, n: int, df_treat: int, df_resid: int) -> None:
    text = page_text(starter, "chapters/03-results")
    if f"n={n}" not in text:
        found = re.findall(r"n=\d+", text)
        raise CheckFailed(f"results chapter should say n = {n}; it says {found[:3]}")
    if not re.search(rf"F\s*\(?{df_treat},{df_resid}\b", text):
        found = re.findall(r"F\s*\(?\d+,\d+", text)
        raise CheckFailed(
            f"results chapter should report F({df_treat}, {df_resid}); it shows {found[:3]}")


def set_switches(starter: Path, **values: bool) -> None:
    script = starter / "R" / "00-clean-data.R"
    src = script.read_text(encoding="utf-8")
    for name, value in values.items():
        pattern = rf"^(\s*{name}\s*<-\s*)(TRUE|FALSE)"
        if not re.search(pattern, src, flags=re.M):
            raise CheckFailed(f"switch `{name}` not found in R/00-clean-data.R")
        src = re.sub(pattern, rf"\g<1>{'TRUE' if value else 'FALSE'}", src, count=1, flags=re.M)
    script.write_text(src, encoding="utf-8")


# ---- checks -----------------------------------------------------------------

def check_first_render(starter: Path) -> None:
    render(starter)
    expect_in_results(starter, 240, 4, 232)


def check_switch_updates(starter: Path) -> None:
    set_switches(starter, exclude_waterlogged=True)
    render(starter)
    expect_in_results(starter, 238, 4, 230)
    set_switches(starter, exclude_waterlogged=False)
    render(starter)
    expect_in_results(starter, 240, 4, 232)


def check_preview_path(starter: Path) -> None:
    """RStudio's Render button renders one chapter, not the whole book."""
    set_switches(starter, exclude_waterlogged=True)
    try:
        render(starter, "chapters/03-results.qmd")
        expect_in_results(starter, 238, 4, 230)
    finally:
        set_switches(starter, exclude_waterlogged=False)


EXPECTED_N = {(False, False): 240, (True, False): 238, (False, True): 192, (True, True): 190}


def check_all_combinations(starter: Path) -> None:
    for combo in itertools.product((False, True), repeat=2):
        set_switches(starter, **dict(zip(SWITCHES, combo)))
        render(starter)
        for chapter in CHAPTERS:
            body = page_html(starter, chapter)
            main = re.search(r"<main\b.*?</main>", body, flags=re.S)
            hit = BAD_VALUES.search(main.group(0) if main else body)
            if hit:
                raise CheckFailed(f"{chapter} contains `{hit.group(0)}` with switches {combo}")
        text = page_text(starter, "chapters/03-results")
        if f"n={EXPECTED_N[combo]}" not in text:
            raise CheckFailed(f"with switches {combo} results should say n = {EXPECTED_N[combo]}")
    set_switches(starter, **dict.fromkeys(SWITCHES, False))


def check_missing_package_message(starter: Path) -> None:
    deps = starter / "DEPENDENCIES"
    original = deps.read_text(encoding="utf-8")
    deps.write_text(original.rstrip() + "\nnotarealpackage\n", encoding="utf-8")
    try:
        proc = run(["quarto", "render", "chapters/03-results.qmd", "--to", "html"],
                   starter, expect_ok=False)
        out = proc.stdout + proc.stderr
        if proc.returncode == 0 or "Open setup.R and click Source" not in out:
            raise CheckFailed("a missing package should stop the render with "
                              "'Open setup.R and click Source'")
    finally:
        deps.write_text(original, encoding="utf-8")


def _edit(path: Path, old: str, new: str) -> str:
    """Apply one exact edit, as the guide's exercise tells a student to; return the original."""
    original = path.read_text(encoding="utf-8")
    if original.count(old) != 1:
        raise CheckFailed(f"exercise text not found exactly once in {path.name}: {old!r}")
    path.write_text(original.replace(old, new), encoding="utf-8")
    return original


def check_exercises(starter: Path) -> None:
    """The practice chapter's exercises 2-4, performed exactly as written."""
    results = starter / "chapters" / "03-results.qmd"
    functions = starter / "R" / "functions.R"

    # Exercise 2: report kg/ha instead of t/ha.
    original = _edit(results, "`{r} round(mean(trials$yield), 1)` t/ha",
                     "`{r} round(mean(trials$yield) * 1000)` kg/ha")
    try:
        render(starter, "chapters/03-results.qmd")
        if not re.search(r"was \d{4} kg/ha", page_text(starter, "chapters/03-results")):
            raise CheckFailed("exercise 2: the sentence should report the mean in kg/ha")
    finally:
        results.write_text(original, encoding="utf-8")

    # Exercise 3: change the accent colour; the figure itself must change.
    def figure_digest() -> str:
        figs = sorted((starter / "_book").rglob("fig-yield-1.*"))
        if not figs:
            raise CheckFailed("exercise 3: the rendered yield figure was not found")
        return hashlib.md5(figs[0].read_bytes()).hexdigest()

    render(starter, "chapters/03-results.qmd")
    before = figure_digest()
    original = _edit(functions, 'ACCENT <- "#0f766e"', 'ACCENT <- "#9a3412"')
    try:
        render(starter, "chapters/03-results.qmd")
        if figure_digest() == before:
            raise CheckFailed("exercise 3: changing ACCENT did not change the figure")
    finally:
        functions.write_text(original, encoding="utf-8")

    # Exercise 4: insert a figure before fig-yield; fig-yield becomes Figure 3.2.
    original = _edit(results, "Mean yield rose from",
                     "Plot yields varied widely (@fig-distribution).\nMean yield rose from")
    src = results.read_text(encoding="utf-8")
    chunk = ('```{r}\n#| label: fig-distribution\n#| fig-cap: "Distribution of plot yields."\n'
             'hist(trials$yield, main = "", xlab = "Grain yield (t/ha)")\n```\n\n')
    results.write_text(src.replace("```{r}\n#| label: fig-yield", chunk + "```{r}\n#| label: fig-yield", 1),
                       encoding="utf-8")
    try:
        render(starter, "chapters/03-results.qmd")
        text = page_text(starter, "chapters/03-results")
        if "Figure 3.2: Grain yield by nitrogen rate" not in text.replace(" :", ":"):
            raise CheckFailed("exercise 4: the yield figure should now be Figure 3.2")
        if "Distribution of plot yields" not in text:
            raise CheckFailed("exercise 4: the new figure's caption is missing")
    finally:
        results.write_text(original, encoding="utf-8")


def _rscript(starter: Path, code: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
    script = starter / ".test-snippet.R"
    script.write_text(code, encoding="utf-8")
    try:
        return run(["Rscript", str(script)], cwd or starter, expect_ok=False)
    finally:
        script.unlink(missing_ok=True)


def check_pdf_figures(starter: Path) -> None:
    """For PDF output Quarto draws figures on R's pdf() device, which does not
    know the website's fonts. The thesis figure must still draw there."""
    proc = _rscript(starter, """
source("R/functions.R")
knitr::opts_knit$set(rmarkdown.pandoc.to = "latex")   # what Quarto sets for PDF
p <- ggplot2::ggplot(data.frame(x = 1:3, y = 1:3), ggplot2::aes(x, y)) +
  ggplot2::geom_point() + theme_thesis()
f <- tempfile(fileext = ".pdf")
pdf(f)
print(p)
invisible(dev.off())
cat("PDF-OK\\n")
""")
    if "PDF-OK" not in proc.stdout:
        tail = "\n".join((proc.stdout + proc.stderr).splitlines()[-6:])
        raise CheckFailed(f"the thesis figure cannot be drawn for PDF output:\n{tail}")


def check_docx_render(starter: Path) -> None:
    """The Word version builds (the guide's route to supervisors)."""
    run(["quarto", "render", "--to", "docx"], starter)


def check_restored_file_with_old_date(starter: Path) -> None:
    """Putting back an older copy of a script (with its old date) must not
    leave the thesis showing the numbers from the newer version."""
    script = starter / "R" / "00-clean-data.R"
    original = script.read_text(encoding="utf-8")
    old_times = (script.stat().st_atime, script.stat().st_mtime)
    set_switches(starter, exclude_waterlogged=True)
    render(starter, "chapters/03-results.qmd")
    expect_in_results(starter, 238, 4, 230)
    script.write_text(original, encoding="utf-8")
    os.utime(script, old_times)  # as a copy from a backup or a ZIP would be
    render(starter, "chapters/03-results.qmd")
    expect_in_results(starter, 240, 4, 232)


def check_missing_output_rebuilt(starter: Path) -> None:
    """Deleting any one file in data/processed/ is safe: rendering remakes it."""
    for name in ("choices.rds", "fit_report.rds", "trials.csv"):
        target = starter / "data" / "processed" / name
        target.unlink(missing_ok=True)
        render(starter, "chapters/02-methods.qmd")
        if not target.exists():
            raise CheckFailed(f"deleting data/processed/{name} was not repaired by rendering")


def check_chunk_from_chapter_folder(starter: Path) -> None:
    """RStudio can run a chapter's chunks from the chapters/ folder (Run Chunk).
    The setup chunk must work from there too."""
    src = (starter / "chapters" / "03-results.qmd").read_text(encoding="utf-8")
    chunk = re.search(r"```\{r\}\n#\| label: setup\n#\| include: false\n(.*?)```", src, flags=re.S)
    if not chunk:
        raise CheckFailed("could not find the setup chunk in 03-results.qmd")
    proc = _rscript(starter, chunk.group(1) + '\ncat("CHUNK-OK", nrow(trials), "\\n")\n',
                    cwd=starter / "chapters")
    if "CHUNK-OK" not in proc.stdout:
        tail = "\n".join((proc.stdout + proc.stderr).splitlines()[-6:])
        raise CheckFailed(f"the setup chunk fails when run from chapters/:\n{tail}")


CHECKS = [check_first_render, check_switch_updates, check_preview_path,
          check_all_combinations, check_missing_package_message, check_exercises,
          check_pdf_figures, check_docx_render, check_restored_file_with_old_date,
          check_missing_output_rebuilt, check_chunk_from_chapter_folder]


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--keep", action="store_true")
    args = ap.parse_args()
    tmp = Path(tempfile.mkdtemp(prefix="starter-test-"))
    starter = build_starter.copy_starter(tmp)
    failures = 0
    try:
        for check in CHECKS:
            try:
                check(starter)
                print(f"PASS {check.__name__}")
            except CheckFailed as e:
                failures += 1
                print(f"FAIL {check.__name__}: {e}")
                if check is check_first_render:
                    break  # nothing else can pass if the first render fails
    finally:
        if args.keep:
            print(f"starter kept at {starter}")
        else:
            shutil.rmtree(tmp, ignore_errors=True)
    print("all checks passed" if failures == 0 else f"{failures} check(s) failed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
