"""Per-tool hook payload adapters. Each tool sends a different JSON shape;
everything else in tools/ works on the normalized form returned here."""
from __future__ import annotations

import json
import os
import re
import shlex

from .common import clip

TOOLS = ("claude", "codex", "antigravity")
# Argument keys that carry file bodies. Never logged (privacy); scanned for secrets by the guard.
CONTENT_KEYS = ("content", "new_string", "old_string", "edits", "patch", "input", "CodeContent", "ReplacementContent", "code")


def _strings(obj, depth=0):
    if depth > 6:
        return
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _strings(v, depth + 1)
    elif isinstance(obj, list):
        for v in obj:
            yield from _strings(v, depth + 1)


def tool_call(tool: str, p: dict) -> tuple[str, dict]:
    """(tool_name, args) of the call a PreToolUse/PostToolUse payload refers to."""
    if tool == "antigravity":
        call = p.get("toolCall") or {}
        return call.get("name", "") or "", call.get("args") or {}
    return p.get("tool_name", "") or "", p.get("tool_input") or {}


def command_tokens(cmd: str) -> list[str]:
    try:
        return shlex.split(cmd)
    except ValueError:
        return cmd.split()


def inspect(tool: str, p: dict) -> tuple[str, list[str], list[str], list[str]]:
    """(tool_name, commands, file paths, written content) a tool call would touch."""
    name, args = tool_call(tool, p)
    commands, paths, content = [], [], []
    if isinstance(args, dict):
        for key in ("command", "cmd", "CommandLine", "commandLine", "script"):
            val = args.get(key)
            if isinstance(val, list):
                commands.append(" ".join(map(str, val)))
            elif isinstance(val, str):
                commands.append(val)
        for key in ("file_path", "path", "filePath", "AbsolutePath", "TargetFile", "notebook_path"):
            val = args.get(key)
            if isinstance(val, str):
                paths.append(val)
        for key in CONTENT_KEYS:
            if key in args:
                content += list(_strings(args[key]))
        for text in content:  # Codex apply_patch names files inside the patch
            paths += re.findall(r"\*\*\* (?:Add|Update|Delete|Move to) File: (.+)", text)
        if not commands and not paths and not content:
            commands = [s for s in _strings(args) if len(s) < 4000]
    return name, commands, paths, content


def decision_output(tool: str, decision: str, reason: str) -> str:
    """decision: deny | ask. Codex documents no 'ask' for PreToolUse, so it gets deny + instructions."""
    if tool == "antigravity":
        return json.dumps({"decision": decision, "reason": reason})
    if tool == "codex" and decision == "ask":
        decision, reason = "deny", reason + " — a human must make this edit (or run without the hook)."
    return json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse", "permissionDecision": decision, "permissionDecisionReason": reason}})


def _tool_error(p: dict):
    resp = p.get("tool_response")
    err = p.get("error")
    if err is None and isinstance(resp, dict):
        if resp.get("is_error") or resp.get("error") or resp.get("exit_code") not in (None, 0):
            err = resp.get("error") or resp.get("stderr") or f"exit_code={resp.get('exit_code')}"
    if p.get("hook_event_name") == "PostToolUseFailure" and not err:
        err = "tool failed"
    return err


def _safe_args(args) -> dict | None:
    """Tool arguments without file bodies (paths and commands stay)."""
    if not isinstance(args, dict) or not args:
        return None
    return {k: (f"<{len(json.dumps(v, ensure_ascii=False))} chars>" if k in CONTENT_KEYS else v) for k, v in args.items()}


def _prompt(text):
    if not text:
        return None
    if os.environ.get("AGENT_LOG_PROMPTS") == "1":
        return clip(text, 600)
    return f"<{len(text)} chars>"  # default: length only (prompts can hold personal or client data)


def normalize(tool: str, p: dict) -> dict:
    """Compact event record for logs/events.jsonl."""
    name, args = tool_call(tool, p)
    safe = _safe_args(args)
    if tool == "antigravity":
        rec = {
            "event": p.get("hookEventName"), "session": p.get("conversationId"), "model": p.get("modelName"),
            "tool_name": name or None, "input": clip(safe, 600) if safe else None,
            "error": clip(p.get("error"), 600) if p.get("error") else None,
            "prompt": _prompt(p.get("lastUserInput")) if p.get("hookEventName") == "PreInvocation" else None,
            "transcript": p.get("transcriptPath"),
        }
    else:
        effort = p.get("effort")
        err = _tool_error(p)
        rec = {
            "event": p.get("hook_event_name"), "session": p.get("session_id"),
            "model": p.get("model") if isinstance(p.get("model"), str) else None,
            "effort": effort.get("level") if isinstance(effort, dict) else effort,
            "agent": p.get("agent_type"), "tool_name": name or None,
            "input": clip(safe, 600) if safe else None,
            "error": clip(err, 600) if err else None,
            "prompt": _prompt(p.get("prompt")),
            "transcript": p.get("transcript_path"),
        }
    rec["tool"] = tool
    exp = os.environ.get("AGENT_EXPERIMENT")
    if exp:
        rec["experiment"] = exp
    return {k: v for k, v in rec.items() if v not in (None, "")}
