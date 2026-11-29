"""Check that the R export and the Python mirror produce the same artifacts.

    python tools/check_writers_agree.py <r-output-dir> <python-output-dir>

Both writers compute from the same committed CSV, so every statistic in
stats.json must match at its stored precision, and both must write the same
set of files. Only provenance and the note are allowed to differ.
Standard library only.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ALLOWED_TO_DIFFER = {"_note", "provenance"}
REQUIRED_STATES = ("all", "clean", "fertilised", "both")


def compare(a: object, b: object, path: str, problems: list[str]) -> None:
    if isinstance(a, dict) and isinstance(b, dict):
        for key in sorted(set(a) | set(b)):
            if path == "" and key in ALLOWED_TO_DIFFER:
                continue
            if key not in a or key not in b:
                problems.append(f"{path}{key}: only in {'R' if key in a else 'Python'}")
                continue
            compare(a[key], b[key], f"{path}{key}.", problems)
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)):
        if abs(a - b) > 1e-9:
            problems.append(f"{path[:-1]}: R {a} vs Python {b}")
    elif a != b:
        problems.append(f"{path[:-1]}: R {a!r} vs Python {b!r}")


def main(r_dir: Path, py_dir: Path) -> int:
    problems: list[str] = []
    r_stats = json.loads((r_dir / "stats.json").read_text(encoding="utf-8"))
    py_stats = json.loads((py_dir / "stats.json").read_text(encoding="utf-8"))
    compare(r_stats, py_stats, "", problems)

    # Every data state the website's demos and editors switch between.
    for name, stats in (("R", r_stats), ("Python", py_stats)):
        for state in REQUIRED_STATES:
            if state not in stats:
                problems.append(f"{name} stats.json has no `{state}` state")

    def files(d: Path) -> set[str]:
        # README.md is the hand-written note in guide/src/generated/, not output.
        return {p.relative_to(d).as_posix() for p in d.rglob("*")
                if p.is_file() and p.name != "README.md"}

    for name in sorted(files(r_dir) ^ files(py_dir)):
        problems.append(f"file {name}: written by only one writer")

    for line in problems:
        print(line)
    print("writers agree" if not problems else f"{len(problems)} difference(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(Path(sys.argv[1]), Path(sys.argv[2])))
