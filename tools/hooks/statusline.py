#!/usr/bin/env python3
"""Claude Code status line: model | effort | context% | session cost | cache hit.

Also writes a cost snapshot to logs/claude_cost.jsonl at most once per
SNAPSHOT_EVERY seconds per session, so tools/cost_report.py can use Claude
Code's own cost estimate (cost.total_cost_usd).
"""
import json
import os
import sys
import time
from pathlib import Path

SNAPSHOT_EVERY = 60

try:
    d = json.load(sys.stdin)
except Exception:
    print("[status unavailable]")
    sys.exit(0)

model = (d.get("model") or {}).get("display_name", "?")
effort = (d.get("effort") or {}).get("level", "-")
ctx = (d.get("context_window") or {}).get("used_percentage") or 0
cost = (d.get("cost") or {}).get("total_cost_usd") or 0
cache = (d.get("prompt_cache") or {}).get("hit_ratio")
five_h = ((d.get("rate_limits") or {}).get("five_hour") or {}).get("used_percentage")

color = "\033[31m" if ctx >= 80 else "\033[33m" if ctx >= 60 else "\033[32m"
parts = [f"[{model}·{effort}]", f"{color}ctx {ctx:.0f}%\033[0m", f"${cost:.2f}"]
if cache is not None:
    parts.append(f"cache {cache * 100:.0f}%")
if five_h is not None:
    parts.append(f"5h {five_h:.0f}%")
if ctx >= 70:
    parts.append("→ /compact 고려")
print(" | ".join(parts))

# ---- cost snapshot (best effort, throttled) ----
try:
    sid = d.get("session_id") or "unknown"
    exp = os.environ.get("AGENT_EXPERIMENT")
    root = Path((d.get("workspace") or {}).get("project_dir") or os.environ.get("CLAUDE_PROJECT_DIR") or ".")
    logdir = root / "logs"
    logdir.mkdir(exist_ok=True)
    stamp = logdir / ".statusline-stamp"          # one file per project: {"<session>": last_write_epoch}
    try:
        stamps = json.loads(stamp.read_text())
    except Exception:
        stamps = {}
    if time.time() - stamps.get(sid, 0) > SNAPSHOT_EVERY:
        stamps[sid] = time.time()
        stamps = dict(sorted(stamps.items(), key=lambda kv: kv[1])[-50:])  # keep the 50 most recent sessions
        stamp.write_text(json.dumps(stamps))
        rec = {
            "ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "tool": "claude",
            "session": sid,
            "model": (d.get("model") or {}).get("id"),
            "effort": effort,
            "cost_usd": cost,
            "duration_ms": (d.get("cost") or {}).get("total_duration_ms"),
            "api_ms": (d.get("cost") or {}).get("total_api_duration_ms"),
            "lines_added": (d.get("cost") or {}).get("total_lines_added"),
            "lines_removed": (d.get("cost") or {}).get("total_lines_removed"),
            "cache_hit": cache,
            **({"experiment": exp} if exp else {}),
        }
        with open(logdir / "claude_cost.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")
except Exception:
    pass
