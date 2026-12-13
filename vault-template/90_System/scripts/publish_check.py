#!/usr/bin/env python3
"""Check a post for personal data before it is published (ADR-0006).

    python publish_check.py <note.md> [more.md ...]

Only the published part is checked: from the `## 본문` heading to the end of the file (this includes
`## 네이버 요약`). A note without `## 본문` is checked from the end of its frontmatter.
Errors (exit 1): absolute paths, e-mail addresses, mobile numbers, secret-key shapes, Syncthing device IDs,
links into the private vault or daily notes, terms from 90_System/publish_blocklist.txt.
Warnings (exit 0): [[wikilinks]] (they do not open on a website), private IP addresses.
Python 3.9+, standard library only.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # no __pycache__ inside the vault

BLOCKLIST = Path(__file__).resolve().parents[1] / "publish_blocklist.txt"
ERRORS = [
    ("absolute path", re.compile(r"(?<![A-Za-z])[A-Za-z]:[\\/]|/Users/|/home/\w")),
    ("e-mail address", re.compile(r"[\w.+-]+@[\w-]+\.[A-Za-z]{2,}")),
    ("mobile number", re.compile(r"(?<!\d)01[016789][-. ]?\d{3,4}[-. ]?\d{4}(?!\d)")),
    ("secret key", re.compile(r"sk-[\w-]{16,}|ghp_\w{20,}|github_pat_\w{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY")),
    ("Syncthing device ID", re.compile(r"\b[A-Z2-7]{7}(?:-[A-Z2-7]{7}){7}\b")),
    ("private or daily note", re.compile(r"\.\./private|obsidianVaults/private|50_Journal/daily")),
]
WARNINGS = [
    ("wikilink (will not open on a website)", re.compile(r"\[\[")),
    ("private IP address", re.compile(r"\b(?:10|192\.168|172\.(?:1[6-9]|2\d|3[01]))(?:\.\d{1,3}){2,3}\b")),
]


def blocklist() -> list[str]:
    if not BLOCKLIST.exists():
        return []
    lines = BLOCKLIST.read_text(encoding="utf-8").splitlines()
    return [w.strip().casefold() for w in lines if w.strip() and not w.lstrip().startswith("#")]


def published_lines(text: str) -> list[tuple[int, str]]:
    """(line number, line) for the part that goes public."""
    lines = text.splitlines()
    start = 0
    if lines and lines[0].strip() == "---":
        end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), 0)
        start = end + 1
    body = next((i for i in range(start, len(lines)) if lines[i].strip() == "## 본문"), None)
    if body is not None:
        start = body + 1
    return [(i + 1, lines[i]) for i in range(start, len(lines))]


def check(path: Path, words: list[str]) -> tuple[list[str], list[str]]:
    errors, warnings = [], []
    for n, line in published_lines(path.read_text(encoding="utf-8")):
        for label, rx in ERRORS:
            if rx.search(line):
                errors.append(f"ERROR {path.name}:{n}: {label}")
        low = line.casefold()
        for w in words:
            if w in low:
                errors.append(f"ERROR {path.name}:{n}: blocklist term")  # the term itself is not printed
        for label, rx in WARNINGS:
            if rx.search(line):
                warnings.append(f"WARN  {path.name}:{n}: {label}")
    return errors, warnings


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__.strip().splitlines()[2].strip())
        return 2
    words = blocklist()
    errors, warnings = [], []
    for a in argv:
        p = Path(a)
        if not p.is_file():
            errors.append(f"ERROR {a}: file not found")
            continue
        e, w = check(p, words)
        errors += e
        warnings += w
    for line in errors + warnings:
        print(line)
    note = "" if BLOCKLIST.exists() else " (no publish_blocklist.txt)"
    print(f"{len(argv)} file(s) checked, {len(errors)} error(s), {len(warnings)} warning(s){note}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
