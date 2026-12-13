"""Shared helpers: paths, JSONL I/O, redaction, timestamps. Stdlib only."""
from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]          # tools/lib/ -> repo root
AGENTKIT = REPO / "agentkit"

REDACT = [
    (re.compile(r"sk-[A-Za-z0-9_-]{16,}"), "sk-***"),
    (re.compile(r"AKIA[0-9A-Z]{16}"), "AKIA***"),
    (re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"), "gh*_***"),
    (re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"), "xox-***"),
    (re.compile(r"hf_[A-Za-z0-9]{20,}"), "hf_***"),
    (re.compile(r"(?i)((?:api[_-]?key|secret|token|password|passwd)\s*[=:]\s*)([^\s\"',]+)"), r"\1***"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]+?-----END [A-Z ]*PRIVATE KEY-----"), "***PRIVATE KEY***"),
]


def redact(text: str) -> str:
    for rx, rep in REDACT:
        text = rx.sub(rep, text)
    return text


def clip(value, limit: int = 2000):
    if value is None:
        return None
    s = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    s = redact(s)
    return s if len(s) <= limit else s[:limit] + f"...[+{len(s) - limit} chars]"


def now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")


def log_dir(payload: dict | None = None) -> Path:
    """Repo-local logs/ — CLAUDE_PROJECT_DIR, Antigravity workspacePaths, or this repo.
    AGENT_LOG_DIR overrides the folder (relative to that root, or absolute)."""
    payload = payload or {}
    root = os.environ.get("CLAUDE_PROJECT_DIR")
    if not root:
        ws = payload.get("workspacePaths")
        root = ws[0] if isinstance(ws, list) and ws else None
    d = Path(root or REPO) / os.environ.get("AGENT_LOG_DIR", "logs")
    d.mkdir(parents=True, exist_ok=True)
    return d


def append_jsonl(path: Path, record: dict) -> None:
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def iter_jsonl(path: Path):
    if not path.exists():
        return
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    yield json.loads(line)
                except json.JSONDecodeError:
                    continue


def load_json(name: str) -> dict:
    return json.loads((AGENTKIT / name).read_text(encoding="utf-8"))


def read_stdin_json() -> dict:
    import sys
    try:
        raw = sys.stdin.read()
        return json.loads(raw) if raw.strip() else {}
    except Exception:
        return {}
