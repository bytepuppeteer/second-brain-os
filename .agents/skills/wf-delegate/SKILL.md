---
name: wf-delegate
description: Decide model tier and whether to hand work to a subagent, to cut cost without losing quality. Use when a task is large, repetitive, search-heavy, or after two failed attempts. 모델 선택, 위임, 라우팅, 비용 절감.
---
# Delegate and route

Tiers (mapping per tool lives in `agentkit/tiers.json`):
- **LOW** — lookup, search, format, bulk mechanical edits, log triage → `scout`, `fast-worker`
- **MID** — normal implementation, drafting, research gathering → main session or `researcher`
- **HIGH** — design, security, regulated domains, hard bugs, final checks → `planner`, `reviewer`, `verifier`

Delegate when
- Output would be large but only a summary matters (search, logs, many files).
- Steps are already decided and mechanical.
- Independent pieces can run in parallel.

Keep in the main session when the task needs the conversation's context or judgment calls.

Escalate one tier after 2 failed attempts at the same step; drop back when the rest is mechanical.
Brief a subagent with: goal, exact inputs/paths, constraints, required return format and length.
