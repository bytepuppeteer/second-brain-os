#!/usr/bin/env python3
"""Cost · cache · error · routing report across Claude Code, Codex and Antigravity.

    python3 tools/report/cost_report.py                    # last 7 days
    python3 tools/report/cost_report.py --days 30 --csv    # + CSV export
    python3 tools/report/cost_report.py --by experiment    # A/B: compare AGENT_EXPERIMENT labels
    python3 tools/report/cost_report.py --prune-days 90    # delete log lines older than 90 days
    sqlite3 logs/agent_logs.sqlite                          # ad-hoc SQL

Prices: agentkit/pricing.json (USD per 1M tokens; null = tokens only).
"""
from __future__ import annotations

import argparse
import csv
import json
import sqlite3
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib.common import REPO, iter_jsonl, load_json  # noqa: E402


def parse_ts(s):
    for fmt in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%S"):
        try:
            dt = datetime.strptime(s or "", fmt)
            return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    return None


def best_key(model, table):
    if not model:
        return None
    hits = [k for k in table if not k.startswith("_") and k.lower() in model.lower()]
    return max(hits, key=len) if hits else None


def price(row, pricing):
    key = best_key(row.get("model"), pricing.get("models", {}))
    if not key:
        return None
    p, total = pricing["models"][key], 0.0
    for field in ("input", "output", "cache_read", "cache_write"):
        n = row.get(field) or 0  # reasoning tokens are already inside output
        if n and p.get(field) is None:
            return None
        total += n / 1e6 * (p.get(field) or 0)
    return total


def tier(model, pricing):
    k = best_key(model, pricing.get("model_tiers", {}))
    return pricing["model_tiers"][k] if k else "?"


def table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    return "\n".join(out + ["| " + " | ".join("" if v is None else str(v) for v in r) + " |" for r in rows])


def usd(v):
    return "n/a" if v is None else f"${v:,.2f}"


def prune(logs: Path, days: int) -> str:
    """Retention: drop JSONL lines and raw/ day files older than `days`."""
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    kept = dropped = 0
    for f in ("events.jsonl", "usage.jsonl", "claude_cost.jsonl"):
        path = logs / f
        if not path.exists():
            continue
        rows = list(iter_jsonl(path))
        keep = [r for r in rows if (parse_ts(r.get("ts")) or cutoff) >= cutoff]
        kept, dropped = kept + len(keep), dropped + len(rows) - len(keep)
        tmp = path.with_suffix(".tmp")
        tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in keep), encoding="utf-8")
        tmp.replace(path)
    for f in (logs / "raw").glob("*.jsonl") if (logs / "raw").exists() else []:
        d = parse_ts(f.stem + "T00:00:00")
        if d and d < cutoff:
            f.unlink()
    return f"pruned {dropped:,} lines older than {days} days, kept {kept:,}"


def build_db(path, events, usage, costs):
    if path.exists():
        path.unlink()
    con = sqlite3.connect(path)
    specs = {
        "events": ["ts", "tool", "event", "session", "model", "effort", "agent", "tool_name", "error", "reason", "input", "experiment"],
        "usage": ["ts", "tool", "session", "model", "calls", "input", "output", "reasoning", "cache_read", "cache_write", "est_usd", "experiment"],
        "claude_cost": ["ts", "session", "model", "effort", "cost_usd", "duration_ms", "api_ms", "lines_added", "lines_removed", "cache_hit", "experiment"],
    }
    for name, cols in specs.items():
        con.execute(f"CREATE TABLE {name} ({', '.join(cols)})")
        data = {"events": events, "usage": usage, "claude_cost": costs}[name]
        con.executemany(f"INSERT INTO {name} VALUES ({', '.join('?' * len(cols))})", [[r.get(c) for c in cols] for r in data])
    con.commit()
    return con


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--csv", action="store_true")
    ap.add_argument("--by", choices=["tool", "experiment"], default="tool")
    ap.add_argument("--logs", default=str(REPO / "logs"))
    ap.add_argument("--prune-days", type=int, help="delete log entries older than N days, then exit")
    args = ap.parse_args()
    logs = Path(args.logs)
    if args.prune_days:
        print(prune(logs, args.prune_days))
        return 0
    pricing = load_json("pricing.json")
    since = datetime.now(timezone.utc) - timedelta(days=args.days)

    def recent(name):
        return [r for r in iter_jsonl(logs / name) if (parse_ts(r.get("ts")) or since) >= since]

    events, costs = recent("events.jsonl"), recent("claude_cost.jsonl")
    latest = {}
    for u in recent("usage.jsonl"):  # several harvests per session -> keep the latest
        latest[(u.get("tool"), u.get("session"), u.get("model"))] = u
    usage = list(latest.values())
    for u in usage:
        u["est_usd"] = price(u, pricing)
    claude_last = {c.get("session"): c for c in costs}

    logs.mkdir(exist_ok=True)
    con = build_db(logs / "agent_logs.sqlite", events, usage, costs)

    group = (lambda r: r.get("experiment") or "(none)") if args.by == "experiment" else (lambda r: r.get("tool"))
    calls = [e for e in events if e.get("event") in ("PostToolUse", "PostToolUseFailure")]
    errs = [e for e in calls if e.get("error")]

    # 0. summary per group (tool or experiment)
    groups = sorted({group(r) for r in events + usage} - {None})
    summary = []
    for g in groups:
        gu = [u for u in usage if group(u) == g]
        gc = [e for e in calls if group(e) == g]
        sessions = {u.get("session") for u in gu} | {e.get("session") for e in gc}
        tokens = sum((u.get("input") or 0) + (u.get("output") or 0) for u in gu)
        cache_in = sum((u.get("input") or 0) + (u.get("cache_read") or 0) + (u.get("cache_write") or 0) for u in gu)
        cache = sum(u.get("cache_read") or 0 for u in gu) / cache_in if cache_in else None
        known = [u["est_usd"] for u in gu if u["est_usd"] is not None]
        n_err = sum(1 for e in gc if e.get("error"))
        summary.append((g, len(sessions - {None}), len(gc), f"{n_err / len(gc):.0%}" if gc else "-",
                        f"{tokens:,}", f"{tokens // max(len(sessions - {None}), 1):,}",
                        "n/a" if cache is None else f"{cache:.0%}", usd(sum(known)) if known else "n/a"))

    # 1. by tool/model
    by_tm = {}
    for u in usage:
        a = by_tm.setdefault((u.get("tool"), u.get("model") or "unknown"), {"s": set(), "in": 0, "out": 0, "cr": 0, "usd": 0.0, "ok": True})
        a["s"].add(u.get("session"))
        a["in"] += u.get("input") or 0
        a["out"] += u.get("output") or 0
        a["cr"] += u.get("cache_read") or 0
        if u["est_usd"] is None:
            a["ok"] = False
        else:
            a["usd"] += u["est_usd"]
    tm_rows = [(t, m, tier(m, pricing), len(a["s"]), f"{a['in']:,}", f"{a['out']:,}", f"{a['cr']:,}", usd(a["usd"] if a["ok"] else None))
               for (t, m), a in sorted(by_tm.items(), key=lambda kv: -(kv[1]["in"] + kv[1]["out"]))]

    # 2. errors
    err_groups = {}
    for e in errs:
        err_groups.setdefault((e.get("tool"), e.get("tool_name")), []).append(e)
    err_rows = []
    for (t, n), lst in sorted(err_groups.items(), key=lambda kv: -len(kv[1]))[:15]:
        total = sum(1 for e in calls if e.get("tool") == t and e.get("tool_name") == n)
        last = (lst[-1].get("error") or "")[:80].replace("|", "/").replace("\n", " ")
        err_rows.append((t, n, len(lst), total, f"{len(lst) / total:.0%}" if total else "-", last))
    denies = [e for e in events if str(e.get("event", "")).startswith("Guard")]

    # 3. routing suggestions
    per_s_calls, per_s_fail = {}, {}
    for e in calls:
        per_s_calls[e.get("session")] = per_s_calls.get(e.get("session"), 0) + 1
        if e.get("error"):
            per_s_fail[e.get("session")] = per_s_fail.get(e.get("session"), 0) + 1
    sugg = []
    for u in usage:
        t, s = tier(u.get("model"), pricing), u.get("session")
        c, f = per_s_calls.get(s, 0), per_s_fail.get(s, 0)
        if t == "HIGH" and (u.get("output") or 0) < 3000 and c <= 5 and f == 0:
            sugg.append(f"`{u.get('tool')}` session `{str(s)[:8]}` used **{u.get('model')}** for a small job ({u.get('output', 0):,} output tokens, {c} tool calls) → try MID/LOW tier.")
        if t in ("LOW", "MID") and c >= 5 and f / c >= 0.3:
            sugg.append(f"`{u.get('tool')}` session `{str(s)[:8]}` on **{u.get('model')}** failed {f}/{c} tool calls → escalate one tier earlier for this task type.")
    tot_in = sum((u.get("input") or 0) + (u.get("cache_read") or 0) + (u.get("cache_write") or 0) for u in usage)
    ratio = sum(u.get("cache_read") or 0 for u in usage) / tot_in if tot_in else None
    if ratio is not None and ratio < 0.5:
        sugg.append(f"Cache hit ratio {ratio:.0%} (<50%): don't edit AGENTS.md/CLAUDE.md or switch models mid-session; batch related work per session.")

    now = datetime.now()
    claude_total = sum(c.get("cost_usd") or 0 for c in claude_last.values())
    lines = [
        f"# Agent report ({now:%Y-%m-%d %H:%M}, last {args.days} days, grouped by {args.by})", "",
        f"- Events {len(events):,} · tool calls {len(calls):,} · errors {len(errs):,} · guard blocks/asks {len(denies):,}",
        f"- Claude Code self-reported cost: {usd(claude_total) if claude_last else 'n/a'} over {len(claude_last)} sessions",
        f"- Pricing table updated: {pricing.get('updated') or '⚠ not set — fill agentkit/pricing.json for $ estimates'}", "",
        f"## 0. Summary by {args.by}",
        table([args.by, "sessions", "tool calls", "error rate", "tokens", "tokens/session", "cache hit", "est. USD"], summary) if summary else "_No data yet._", "",
        "## 1. Tokens & spend by tool/model",
        table(["tool", "model", "tier", "sessions", "input", "output", "cache read", "est. USD"], tm_rows) if tm_rows else "_No usage yet (harvested at SessionEnd/Stop)._", "",
        "## 2. Tool errors (top 15)",
        table(["tool", "tool_name", "errors", "calls", "rate", "last error"], err_rows) if err_rows else "_None._", "",
        "## 3. Guard decisions (last 10)",
        table(["ts", "tool", "decision", "reason"], [(d.get("ts"), d.get("tool"), d.get("event", "")[5:].lower(), (d.get("reason") or "")[:100].replace("|", "/")) for d in denies[-10:]]) if denies else "_None._", "",
        "## 4. Routing & efficiency suggestions",
        *([f"- {s}" for s in sugg[:20]] or ["- No changes suggested."]),
    ]
    out_dir = logs / "reports"
    out_dir.mkdir(exist_ok=True)
    out = out_dir / f"report-{now:%Y%m%d-%H%M%S}.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    if args.csv:
        for name in ("events", "usage", "claude_cost"):
            cur = con.execute(f"SELECT * FROM {name}")
            with open(out_dir / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow([c[0] for c in cur.description])
                w.writerows(cur.fetchall())
    con.close()
    print("\n".join(lines[:5]) + f"\nReport: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
