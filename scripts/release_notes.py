"""Extract one version's section from CHANGELOG.md for a GitHub Release body.

Usage:
    python scripts/release_notes.py 0.4.7        # or v0.4.7
    python scripts/release_notes.py 0.4.7 --out notes.md

The CHANGELOG uses Keep-a-Changelog headers like ``## [0.4.7] - 2026-12-12``.
This prints everything after that header up to (but not including) the next
``## [`` header.  Exit code 1 if the version section is not found.

Used by the CI ``release`` job and by local ``gh release create`` backfill, so
the release body always comes from CHANGELOG.md (never a desktop file).
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEADER_RE = re.compile(r"^##\s+\[([^\]]+)\]")


def extract(changelog: str, version: str) -> str:
    version = version.lstrip("v")
    lines = changelog.splitlines()
    start = None
    for i, line in enumerate(lines):
        m = HEADER_RE.match(line)
        if m and m.group(1).strip() == version:
            start = i + 1
            break
    if start is None:
        raise SystemExit(f"version {version!r} not found in CHANGELOG.md")

    body = []
    for line in lines[start:]:
        if HEADER_RE.match(line):
            break
        body.append(line)
    return "\n".join(body).strip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", help="version, e.g. 0.4.7 or v0.4.7")
    parser.add_argument("--changelog", default=str(ROOT / "CHANGELOG.md"))
    parser.add_argument("--out", help="write to this file instead of stdout")
    args = parser.parse_args()

    text = Path(args.changelog).read_text(encoding="utf-8")
    notes = extract(text, args.version)
    if args.out:
        Path(args.out).write_text(notes, encoding="utf-8")
    else:
        sys.stdout.write(notes)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
