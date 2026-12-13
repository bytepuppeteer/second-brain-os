#!/usr/bin/env python3
"""Universal hook logger. Never blocks the agent (always exit 0, silent).

    python3 tools/hooks/log_event.py --tool claude|codex|antigravity [--harvest-usage]

events.jsonl  one normalized line per hook event (redacted, clipped)
usage.jsonl   per-model token totals harvested from the transcript (--harvest-usage, on SessionEnd/Stop)
raw/DATE.jsonl full redacted payload when AGENT_LOG_FULL=1
Privacy: prompts are stored as length only unless AGENT_LOG_PROMPTS=1; file bodies are never stored.
Set AGENT_EXPERIMENT=<label> to tag events for A/B comparison in the report.
Retention: python3 tools/report/cost_report.py --prune-days 90
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib import usage  # noqa: E402
from lib.adapters import TOOLS, normalize  # noqa: E402
from lib.common import append_jsonl, log_dir, now, read_stdin_json, redact  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tool", choices=TOOLS, required=True)
    ap.add_argument("--harvest-usage", action="store_true")
    args = ap.parse_args()
    payload = read_stdin_json()
    try:
        logs = log_dir(payload)
        ts = now()
        rec = {"ts": ts, **normalize(args.tool, payload)}
        append_jsonl(logs / "events.jsonl", rec)
        if os.environ.get("AGENT_LOG_FULL") == "1":
            (logs / "raw").mkdir(exist_ok=True)
            append_jsonl(logs / "raw" / f"{time.strftime('%Y-%m-%d')}.jsonl",
                         {"ts": ts, "tool": args.tool, "payload": redact(json.dumps(payload, ensure_ascii=False))[:20000]})
        if args.harvest_usage:
            for row in usage.harvest(args.tool, rec.get("transcript")):
                extra = {"experiment": rec["experiment"]} if rec.get("experiment") else {}
                append_jsonl(logs / "usage.jsonl", {"ts": ts, "tool": args.tool, "session": rec.get("session"), **extra, **row})
    except Exception as exc:
        try:
            sys.stderr.write(f"log_event: {exc}\n")
        except Exception:
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
