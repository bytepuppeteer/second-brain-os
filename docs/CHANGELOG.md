# Changelog

## Unreleased
Added
- `/post-outline`, `/post-review` skills and `90_System/scripts/publish_check.py` (personal-data check before publishing); `ADR-0006`; README 글쓰기 section; ontology 1.3.0 (post status meanings).
- `vault-template/.stignore-shared` + `.stignore`: Syncthing ignore rules (no `.git`, AI raw logs or workspace files on phones); `ADR-0005`; README 모바일 section (Syncthing, Remote Control).

Fixes
- `check_vault.py` skips `90_System/logs` (cost reports are Markdown without frontmatter).
- `AGENTS.md`, `/weekly-review`: run shell commands from the vault root without `cd`; Claude Code blocks compound `cd` commands with relative reads when Read deny rules exist.

## 0.6.0 — 2026-12-13 (work log + weekly review)
Added
- `tools/lib/common.py`: `AGENT_LOG_DIR` env var moves the log folder (relative to the project or absolute); selftest covers it.
- `vault-template/90_System/tools/`: copy of the logging hook and cost report, wired to 6 Claude Code hooks with `AGENT_LOG_DIR=90_System/logs`; raw logs are git-ignored.
- `/weekly-review` skill, `weekly_stats.py` (daily notes, habits, wiki activity, commits, AI usage), `templates/weekly.md`, `ADR-0004`.
Changed
- Ontology 1.2.1 (weekly template). `AGENTS.md` gains a 기록 section.
- `wiki-ingest`: tables get a `출처:` line; wrong-looking commands, options or numbers in a source are kept as written and flagged under 미확인·충돌 instead of silently fixed; English-only terms keep English names.
- `vault-template/AGENTS.md`: commit section (Conventional Commits with vault scopes, English body ending in a `Verified:` line); the AI proposes a title and description after each task.
Fixes
- `wiki_lint.py` no longer writes `__pycache__` into the vault; `.gitignore` ignores Python bytecode.

## 0.5.0 — 2026-12-13 (LLM Wiki loop)
Added
- `vault-template/.claude/skills/`: `/wiki-ingest`, `/wiki-query`, `/wiki-lint` (manual only, `disable-model-invocation: true`).
- `vault-template/90_System/scripts/check_vault.py` (ontology check) and `wiki_lint.py` (orphans, index coverage, broken `source`, kind/folder/name rules, stale summaries). Python 3.9+, stdlib only.
- `vault-template/30_Wiki/index.md`, `log.md`; `ADR-0003 LLM Wiki 운영 방식`.
Changed
- `AGENTS.md`: Obsidian syntax follows the official obsidian-skills plugin (obsidianmd/obsidian-skills) but the ontology wins on properties; renames/moves only via Obsidian CLI `rename`/`move` so links update. README install step adds the plugin.
- Ontology 1.2.0: wiki pages require `kind` (`summary`/`concept`/`answer`); wiki naming rules. `AGENTS.md` gains an LLM Wiki section.

## 0.4.2 — 2026-12-13 (ontology 1.1.0)
Changed
- `vault-template/90_System/ontology.md` 1.1.0: type `prompt` (`90_System/prompts`), source media `report` and `mixed`, optional book properties (`title`, `published`, `coverUrl`, `rating`).

## 0.4.1 — 2026-12-13 (Windows line endings)
Fixes
- `agentkit.py build` wrote generated files with CRLF on Windows, so `check` reported 30 false drifts. All writes now go through `write_lf()` (UTF-8, LF on every OS; Python 3.9 compatible).
- `.gitattributes`: `* text=auto eol=lf`, so Windows clones (`core.autocrlf=true`) also check out LF and `check` passes there.

## 0.4.0 — 2026-12-13 (vault template, public release)
Added
- `vault-template/`: Obsidian vault skeleton (folders 00–90, `AGENTS.md`/`CLAUDE.md`, permission settings that block `10_Sources` writes and a private vault outside the folder, ontology v1.0.0, 8 core-plugin templates, sample ADR).
- `LICENSE` (MIT). Repository published as `second-brain-os`.
Changed
- README: describes both components; quick start removes `vault-template/` when copying into a code repo.

## 0.3.0 — 2026-12-10 (review hardening)
Security
- Guard: secret paths inside shell commands (`cat ~/.ssh/id_rsa`), `+refspec` force-push, split `rm -r -f`, `find / -delete`, env dumps.
- Guard: credentials written into files are blocked (sk-, AKIA, gh*_, github_pat_, xox*, hf_, AIza, private keys).
- Guard: edits to the agent's own guardrails (settings, hooks, policy, MCP, CI) need a human (Claude/Antigravity ask, Codex deny).
- Claude settings: matching `ask` rules for guardrail files; `.env` Write denied; user template enables the OS sandbox.
- Logs: prompts stored as length only unless `AGENT_LOG_PROMPTS=1`; file bodies never stored; `--prune-days` retention.
Fixes
- Removed `CLAUDE_CODE_SUBAGENT_MODEL` (could override per-agent tiers).
- User-level statusline pointed at a v1 path; removed (project sets it).
- Hooks run on Python 3.9+ (macOS default); Antigravity hooks resolve the repo root instead of relying on cwd.
- User-level instruction templates no longer duplicate project rules (double token cost).
Added
- `agentkit.py check` + `.github/workflows/agent-config.yml` (lint, drift check, self-test).
- MCP templates: `.mcp.json.example` (Claude), `.agents/mcp_config.json.example` (Antigravity), commented `[mcp_servers]` (Codex).
- `ai` pack: ai-model-select, ai-eval, ai-rag (61 skills).
- `VERSION`, this changelog. Self-test: 75 checks.

## 0.2.0 — 2026-12-10
- Single source `agentkit/` → generated config for 3 tools; 58 atomic skills in 12 packs with presets; tier routing; A/B report.

## 0.1.0 — 2026-12-10
- First template: shared AGENTS.md, 12 domain skills, hooks, cost report.
