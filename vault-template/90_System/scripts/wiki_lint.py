#!/usr/bin/env python3
"""Structural check of 30_Wiki (ADR-0003). Content checks (contradictions, missing concepts) are done by /wiki-lint.

    python wiki_lint.py [--vault PATH]

Errors (exit 1): wiki page missing from index.md, index.md entry with no page, `source` link that resolves to
nothing, wrong folder or name for its kind.
Warnings (exit 0): orphan page (no link from any note except index.md/log.md), summary older than its source.
Python 3.9+, standard library only.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
import unicodedata
from pathlib import Path

sys.dont_write_bytecode = True  # no __pycache__ inside the vault
sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_vault import frontmatter  # noqa: E402  (same folder)

LINK = re.compile(r"!?\[\[([^\]|#]+)")
CODE = re.compile(r"```.*?```|`[^`\n]*`", re.S)  # links inside code are not links in Obsidian either
SYSTEM = {"index", "log"}
RULES = {  # kind -> (folder under 30_Wiki, required name suffix or None)
    "summary": ("summaries", " (요약)"),
    "concept": ("concepts", None),
    "answer": ("answers", " (답변)"),
}


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def targets(text: str) -> set[str]:
    return {nfc(t.strip().split("/")[-1].removesuffix(".md")) for t in LINK.findall(CODE.sub("", text)) if t.strip()}


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--vault", type=Path, default=Path(__file__).resolve().parents[2])
    vault = ap.parse_args().vault
    wiki = vault / "30_Wiki"

    notes: dict[str, Path] = {}  # name -> path, whole vault
    for root, dirs, files in os.walk(vault):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for f in files:
            if f.endswith(".md"):
                notes.setdefault(nfc(f[:-3]), Path(root) / f)
    names_all = set(notes)
    for root, dirs, files in os.walk(vault):  # attachments count as link targets too
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        names_all |= {nfc(f) for f in files}

    pages = {n: p for n, p in notes.items() if wiki in p.parents and not (p.parent == wiki and n in SYSTEM)}
    index_path = wiki / "index.md"
    index_links = targets(index_path.read_text(encoding="utf-8")) if index_path.exists() else set()

    inbound: dict[str, int] = {n: 0 for n in pages}
    for n, p in notes.items():
        if p.parent == wiki and n in SYSTEM:
            continue
        for t in targets(p.read_text(encoding="utf-8", errors="replace")):
            if t in inbound and t != n:
                inbound[t] += 1

    errors, warnings = [], []
    if not index_path.exists():
        errors.append("30_Wiki/index.md is missing")
    for n, p in sorted(pages.items()):
        rel = p.relative_to(vault).as_posix()
        text = p.read_text(encoding="utf-8", errors="replace")
        fm = frontmatter(text) or {}
        kind = fm.get("kind", "")
        if n not in index_links:
            errors.append(f"{rel}: not listed in index.md")
        if kind not in RULES:
            errors.append(f"{rel}: kind '{kind}' must be one of {', '.join(RULES)}")
        else:
            folder, suffix = RULES[kind]
            if p.parent != wiki / folder:
                errors.append(f"{rel}: kind {kind} belongs in 30_Wiki/{folder}/")
            if suffix and not n.endswith(suffix):
                errors.append(f"{rel}: kind {kind} name must end with '{suffix}'")
            if not suffix and n.endswith((" (요약)", " (답변)")):
                errors.append(f"{rel}: concept name must not end with (요약)/(답변)")
        sources = targets(fm.get("source", ""))
        for s in sorted(sources - names_all):
            errors.append(f"{rel}: source [[{s}]] does not exist")
        if inbound[n] == 0:
            warnings.append(f"{rel}: orphan (no links from other notes)")
        if kind == "summary":
            for s in sources & set(notes):
                if notes[s].stat().st_mtime > p.stat().st_mtime:
                    warnings.append(f"{rel}: source [[{s}]] changed after this summary → /wiki-ingest again")
    for t in sorted(index_links - set(pages)):
        errors.append(f"index.md: [[{t}]] has no page in 30_Wiki")

    for e in errors:
        print("ERROR", e)
    for w in warnings:
        print("WARN ", w)
    print(f"{len(pages)} wiki pages, {len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
