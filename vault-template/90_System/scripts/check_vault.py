#!/usr/bin/env python3
"""Check every note in the vault against 90_System/ontology.md (v1.2.0).

    python check_vault.py [--vault PATH]

Errors (exit 1): missing frontmatter, unknown type, missing required property, bad date or allowed value,
duplicate file names. Info only: links that point to notes not written yet.
Skipped: 00_Inbox (exempt by the ontology), 90_System/templates, 90_System/migration, 90_System/logs, hidden folders,
AGENTS.md / CLAUDE.md / README.md at the vault root, and 30_Wiki/index.md, 30_Wiki/log.md.
The rules below mirror ontology.md; if they differ, ontology.md is right and this file must be updated.
Python 3.9+, standard library only.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
import unicodedata
from pathlib import Path

REQUIRED = {  # type -> extra required properties (common: type, created)
    "source": ["medium", "status"], "note": ["status"], "moc": [], "wiki": ["kind", "source", "author"],
    "project": ["status"], "content": ["up", "status", "author"], "daily": [], "weekly": [],
    "decision": ["status"], "prompt": [],
}
STATUS = {"idea", "draft", "active", "done", "archived"}
STATUS_DECISION = {"proposed", "accepted", "superseded"}
MEDIUM = {"source": {"lecture", "book", "article", "video", "paper", "web", "report", "mixed"},
          "content": {"chapter", "script", "post", "resume", "page"}}
AUTHOR = {"me", "ai", "mixed"}
KIND = {"summary", "concept", "answer"}
SKIP_DIRS = {"00_Inbox", "90_System/templates", "90_System/migration", "90_System/logs"}  # logs: generated reports
SKIP_ROOT_FILES = {"AGENTS.md", "CLAUDE.md", "README.md"}  # instructions for AI tools, not notes
SKIP_FILES = {"30_Wiki/index.md", "30_Wiki/log.md"}  # wiki system files, no frontmatter
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
LINK = re.compile(r"!?\[\[([^\]|#]+)")


def frontmatter(text: str) -> dict | None:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    props, key = {}, None
    for line in lines[1:]:
        if line.strip() == "---":
            return props
        if line[:1] not in (" ", "\t", "-") and ":" in line:
            key, val = line.split(":", 1)
            key = key.strip()
            props[key] = val.strip().strip("'\"")
        elif key and line.strip():
            props[key] = (props[key] + " " + line.strip()).strip()
    return None


def notes(vault: Path):
    for root, dirs, files in os.walk(vault):
        rel_root = Path(root).relative_to(vault).as_posix()
        dirs[:] = [d for d in dirs if not d.startswith(".")
                   and (f"{rel_root}/{d}" if rel_root != "." else d) not in SKIP_DIRS]
        for f in files:
            if not (rel_root == "." and f in SKIP_ROOT_FILES) and f"{rel_root}/{f}" not in SKIP_FILES:
                yield Path(root) / f


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--vault", type=Path, default=Path(__file__).resolve().parents[2])
    vault = ap.parse_args().vault

    errors, names, targets, count = [], {}, [], 0
    all_names = set()
    for root, dirs, files in os.walk(vault):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        all_names |= {unicodedata.normalize("NFC", f.removesuffix(".md")) for f in files}

    for path in notes(vault):
        rel = path.relative_to(vault).as_posix()
        base = unicodedata.normalize("NFC", path.name)
        if base in names and path.suffix == ".md":
            errors.append(f"{rel}: same file name as {names[base]}")
        names[base] = rel
        if path.suffix != ".md":
            continue
        count += 1
        text = path.read_text(encoding="utf-8", errors="replace")
        targets += [unicodedata.normalize("NFC", t.strip().split("/")[-1].removesuffix(".md"))
                    for t in LINK.findall(text)]
        fm = frontmatter(text)
        if fm is None:
            errors.append(f"{rel}: no frontmatter")
            continue
        typ = fm.get("type", "")
        if typ not in REQUIRED:
            errors.append(f"{rel}: unknown type '{typ}'")
            continue
        for key in ["created", *REQUIRED[typ]]:
            if not fm.get(key):
                errors.append(f"{rel}: missing '{key}'")
        if fm.get("created") and not DATE.match(fm["created"]):
            errors.append(f"{rel}: created '{fm['created']}' is not YYYY-MM-DD")
        status = fm.get("status")
        if status and status not in (STATUS_DECISION if typ == "decision" else STATUS):
            errors.append(f"{rel}: status '{status}' not allowed")
        if fm.get("medium") and typ in MEDIUM and fm["medium"] not in MEDIUM[typ]:
            errors.append(f"{rel}: medium '{fm['medium']}' not allowed for {typ}")
        if typ == "wiki" and fm.get("kind") and fm["kind"] not in KIND:
            errors.append(f"{rel}: kind '{fm['kind']}' not allowed")
        if fm.get("author") and fm["author"] not in AUTHOR:
            errors.append(f"{rel}: author '{fm['author']}' not allowed")

    unresolved = [t for t in targets if t not in all_names]
    for e in errors:
        print("ERROR", e)
    print(f"{count} notes checked, {len(errors)} error(s). "
          f"Links: {len(targets)}, not written yet: {len(unresolved)} ({len(set(unresolved))} distinct)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
