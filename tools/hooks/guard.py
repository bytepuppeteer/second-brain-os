#!/usr/bin/env python3
"""PreToolUse safety guard for Claude Code, Codex and Antigravity.

Policy: agentkit/policy.json
  dangerous_commands  -> deny
  secret_paths        -> deny  (file args AND paths inside shell commands)
  secret_content      -> deny  (credentials being written into files)
  protected_paths     -> ask   (the agent's own guardrails; Codex: deny)
Silent exit 0 = no decision (normal permission flow). Never crashes the agent.
    python3 tools/hooks/guard.py --tool claude|codex|antigravity
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib.adapters import TOOLS, command_tokens, decision_output, inspect  # noqa: E402
from lib.common import append_jsonl, load_json, log_dir, now, read_stdin_json  # noqa: E402

I = re.IGNORECASE
WRITE_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit", "apply_patch", "edit_file", "write_file", "replace_file_content"}
SHELL_WRITE = re.compile(r"(\bsed\s+(-[a-z]*\s+)*-i|>|\btee\b|\bmv\b|\bcp\b|\brm\b|\bchmod\b|\btruncate\b|\bperl\s+-[a-z]*i)", I)


def _match_path(path: str, patterns: list[str], exceptions: list[str] = ()) -> bool:
    norm = path.replace("\\", "/").strip("'\"")
    if any(re.search(x, norm, I) for x in exceptions):
        return False
    return any(re.search(s, norm, I) for s in patterns)


def check(policy: dict, name: str, commands: list[str], paths: list[str], content: list[str]) -> tuple[str, str] | None:
    exc = policy.get("secret_path_exceptions", [])
    for cmd in commands:
        for pattern, reason in policy["dangerous_commands"]:
            if re.search(pattern, cmd, I):
                return "deny", f"Blocked by policy: {reason} -> `{cmd[:120]}`"
        for tok in command_tokens(cmd):
            if "/" in tok or tok.startswith("."):
                if _match_path(tok, policy["secret_paths"], exc):
                    return "deny", f"Blocked by policy: command touches a secret file -> {tok}"
    for p in paths:
        if _match_path(p, policy["secret_paths"], exc):
            return "deny", f"Blocked by policy: secret file access -> {p}"
    for text in content:
        for pattern, label in policy.get("secret_content", []):
            if re.search(pattern, text):
                return "deny", f"Blocked by policy: {label} would be written into a file; use an env var or secret store"
    targets = list(paths) if (name in WRITE_TOOLS or content) else []
    targets += [t for c in commands if SHELL_WRITE.search(c) for t in command_tokens(c) if "/" in t or t.startswith(".")]
    for t in targets:
        if _match_path(t, policy.get("protected_paths", [])):
            return "ask", f"Guardrail file: {t} controls agent permissions/hooks"
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tool", choices=TOOLS, required=True)
    tool = ap.parse_args().tool
    payload = read_stdin_json()
    if not payload:
        return 0
    try:
        policy = load_json("policy.json")
        name, commands, paths, content = inspect(tool, payload)
        result = check(policy, name, commands, paths, content)
    except Exception as exc:  # a broken policy must not brick the agent
        sys.stderr.write(f"guard: {exc}\n")
        return 0
    if result:
        decision, reason = result
        print(decision_output(tool, decision, reason))
        try:
            append_jsonl(log_dir(payload) / "events.jsonl", {"ts": now(), "tool": tool, "event": f"Guard{decision.title()}",
                         "session": payload.get("session_id") or payload.get("conversationId"),
                         "tool_name": name, "reason": reason})
        except Exception:
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
