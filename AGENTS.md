# AGENTS.md

<!-- Rule for this file: every line must be something an agent cannot infer by reading the repo.
     Overviews, folder tours, personas and linter-enforced style are deliberately absent:
     studies found they raise cost ~20% without improving task success (docs/RESEARCH.md).
     Procedures live in skills (loaded on demand). Review edits to this file like code. -->

## Working rules
- Reply in Korean. Code, identifiers, commit messages in English.
- Think first: state assumptions in one line; ask only when a wrong guess is costly; name a simpler option if one exists.
- Simplicity: the minimum change or content that solves the task. No speculative features, abstractions or options.
- Surgical: touch only what the task needs; match local style; report unrelated problems instead of fixing them.
- Goal-driven: turn the task into a check (test, command, source) and show it passing before saying done.
- Use the matching skill for domain work instead of improvising a procedure.

## Commands (EDIT: only non-obvious ones)
- Test: `<cmd>`  <!-- e.g. pytest -m "not integration"  (integration suite needs a live DB) -->
- Lint + format: `<cmd>` · Type-check: `<cmd>` · Build: `<cmd>`

## Gotchas (EDIT)
- `<generated/dir>` is produced by `<cmd>`; never edit it by hand.
- `.claude/{agents,rules,skills}`, `.codex/agents`, `.agents/{agents,rules,skills}` are generated from `agentkit/` by `python3 tools/agentkit.py build`.

## Hard limits
- Never read, print or commit secrets (`.env*`, `*.pem`, `*.key`, `secrets/`).
- Never force-push, `git reset --hard`, or delete outside the repo.
- Guardrail files (`.claude/settings*.json`, `.codex/`, `.mcp.json`, `agentkit/policy.json`, `tools/hooks/`) change only with human approval.
- Medical, legal, tax, accounting, finance, audit: cite current official sources with dates and mark "전문가 확인 필요" where a decision depends on it.
