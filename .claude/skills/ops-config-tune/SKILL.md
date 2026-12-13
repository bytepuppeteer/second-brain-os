---
name: ops-config-tune
description: Maintain the agent setup - prune AGENTS.md, tune skills, tiers and packs, rebuild, measure with A/B. 에이전트 설정 개선, 지침 정리, 스킬 튜닝.
disable-model-invocation: true
---
# Tune the setup

- AGENTS.md: delete any line an agent could infer from the repo; keep commands, gotchas, hard limits.
- Skill never triggers → sharpen its description keywords; triggers wrongly → add "Not for …".
- Change routing in `agentkit/tiers.json`, packs in `agentkit/packs.json`, then `python3 tools/agentkit.py build`.
- A/B: run the same 10-20 tasks with `AGENT_EXPERIMENT=a` and `=b`, compare with `cost_report.py --by experiment`.
- `python3 tools/agentkit.py check` must pass (CI runs it); commit config changes separately with the metric that motivated them.
