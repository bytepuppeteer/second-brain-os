"""Token-usage harvesters for session transcripts (one function per format)."""
from __future__ import annotations

import json
import os
from pathlib import Path

from .common import iter_jsonl


def claude(path: Path) -> list[dict]:
    """Claude Code JSONL: assistant lines carry message.model + message.usage (dedupe by message id)."""
    seen, rows = set(), []
    for obj in iter_jsonl(path):
        msg = obj.get("message") if isinstance(obj, dict) else None
        if not isinstance(msg, dict) or not isinstance(msg.get("usage"), dict):
            continue
        mid = msg.get("id") or obj.get("uuid")
        if mid in seen:
            continue
        seen.add(mid)
        u = msg["usage"]
        rows.append({"model": msg.get("model"), "input": u.get("input_tokens") or 0,
                     "output": u.get("output_tokens") or 0,
                     "cache_read": u.get("cache_read_input_tokens") or 0,
                     "cache_write": u.get("cache_creation_input_tokens") or 0})
    return rows


def codex(path: Path) -> list[dict]:
    """Codex rollout JSONL: event_msg/token_count holds cumulative totals; keep the last."""
    model, last = None, None
    for obj in iter_jsonl(path):
        pl = obj.get("payload") if isinstance(obj, dict) else None
        if not isinstance(pl, dict):
            continue
        if obj.get("type") == "turn_context" and pl.get("model"):
            model = pl["model"]
        if pl.get("type") == "token_count":
            tot = (pl.get("info") or {}).get("total_token_usage")
            if isinstance(tot, dict):
                last = tot
    if not last:
        return []
    cached = last.get("cached_input_tokens") or 0
    return [{"model": model, "input": max((last.get("input_tokens") or 0) - cached, 0),
             "output": last.get("output_tokens") or 0, "reasoning": last.get("reasoning_output_tokens") or 0,
             "cache_read": cached, "cache_write": 0}]


def generic(path: Path) -> list[dict]:
    """Fallback (used for Antigravity): any dict that looks like a usage block."""
    rows = []

    def walk(o, model=None):
        if isinstance(o, dict):
            model = o.get("model") or o.get("modelName") or model
            keys = set(o)
            if {"input_tokens", "output_tokens"} <= keys or {"promptTokenCount", "candidatesTokenCount"} <= keys:
                rows.append({"model": model if isinstance(model, str) else None,
                             "input": o.get("input_tokens") or o.get("promptTokenCount") or 0,
                             "output": o.get("output_tokens") or o.get("candidatesTokenCount") or 0,
                             "cache_read": o.get("cache_read_input_tokens") or o.get("cachedContentTokenCount") or 0,
                             "cache_write": o.get("cache_creation_input_tokens") or 0})
                return
            for v in o.values():
                walk(v, model)
        elif isinstance(o, list):
            for v in o:
                walk(v, model)

    try:
        if path.suffix == ".jsonl":
            for obj in iter_jsonl(path):
                walk(obj)
        else:
            walk(json.loads(path.read_text(encoding="utf-8", errors="replace")))
    except Exception:
        pass
    return rows


PARSERS = {"claude": claude, "codex": codex}


def harvest(tool: str, transcript: str | None) -> list[dict]:
    """Per-model totals for one session transcript."""
    if not transcript:
        return []
    path = Path(os.path.expanduser(transcript))
    if not path.is_file():
        return []
    rows = PARSERS.get(tool, generic)(path) or generic(path)
    agg: dict[str, dict] = {}
    for r in rows:
        a = agg.setdefault(r.get("model") or "unknown", {"model": r.get("model") or "unknown", "calls": 0,
                           "input": 0, "output": 0, "reasoning": 0, "cache_read": 0, "cache_write": 0})
        a["calls"] += 1
        for k in ("input", "output", "reasoning", "cache_read", "cache_write"):
            a[k] += int(r.get(k) or 0)
    return list(agg.values())
