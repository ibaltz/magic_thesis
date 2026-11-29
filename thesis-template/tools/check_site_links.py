"""Check that every in-page link in the built guide lands on an element.

    python thesis-template/tools/check_site_links.py guide/dist/index.html

Standard library only. Exit 1 and list the broken anchors if any.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path


def main(page: Path) -> int:
    html = page.read_text(encoding="utf-8")
    ids = set(re.findall(r'\sid="([^"]+)"', html))
    targets = set(re.findall(r'href="(?:[^"#]*)#([^"]+)"', html))
    broken = sorted(t for t in targets if t not in ids)
    for t in broken:
        print(f"broken link: #{t}")
    print(f"{len(targets)} anchors checked, {len(broken)} broken")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
