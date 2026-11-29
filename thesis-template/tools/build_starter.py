"""Build the student starter: the thesis template minus the repository's own
machinery (the website export, these tools, and anything derived).

    python tools/build_starter.py --out some/dir         -> some/dir/magic-thesis-starter/
    python tools/build_starter.py --out starter.zip      -> starter.zip

Standard library only, so it runs the same on Windows and on the CI runner.
"""

from __future__ import annotations

import argparse
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parents[1]
FOLDER = "magic-thesis-starter"

# Paths relative to the template root. Directories exclude everything inside.
EXCLUDE = {
    "R/02-export-site-artifacts.R",
    "tools",
    "data/processed",
    "_book",
    ".quarto",
    "_freeze",
    ".Rproj.user",
    ".Rhistory",
    ".RData",
}


def _excluded(rel: Path) -> bool:
    parts = rel.parts
    return any(
        "/".join(parts[: i + 1]) in EXCLUDE for i in range(len(parts))
    ) or rel.name.endswith("_files") or rel.name == "__pycache__"


def copy_starter(dest_parent: Path) -> Path:
    """Copy the starter into dest_parent/magic-thesis-starter and return it."""
    dest = dest_parent / FOLDER
    if dest.exists():
        shutil.rmtree(dest)
    for src in sorted(TEMPLATE.rglob("*")):
        rel = src.relative_to(TEMPLATE)
        if _excluded(rel) or src.is_dir():
            continue
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, target)
    return dest


def build(out: Path) -> Path:
    out = out.resolve()
    if out.suffix != ".zip":
        out.mkdir(parents=True, exist_ok=True)
        return copy_starter(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        folder = copy_starter(Path(tmp))
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
            for f in sorted(folder.rglob("*")):
                if f.is_file():
                    zf.write(f, Path(FOLDER) / f.relative_to(folder))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", required=True, help="a directory, or a path ending in .zip")
    built = build(Path(ap.parse_args().out))
    print(f"starter written to {built}", file=sys.stderr)
