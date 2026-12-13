---
name: meta-write-skill
description: Create or improve an Agent Skill in agentkit/skills following the open SKILL.md standard. 스킬 작성, 스킬 개선.
disable-model-invocation: true
---
# Write a skill

1. One job per skill. If the body needs "and also", split it.
2. Folder `agentkit/skills/<pack>/<name>/SKILL.md`; `name` = folder, lowercase-hyphen, ≤ 64 chars.
3. `description` (≤ 1024 chars, aim ≤ 250): what it does + when to use + Korean trigger words + "Not for … (use …)" if it collides.
4. Body ≤ 40 lines: numbered procedure, output template, hard rules. State what, not why.
5. Long tables/examples → `references/*.md` (one level deep); repeatable logic → `scripts/`.
6. `python3 tools/agentkit.py lint && python3 tools/agentkit.py build`, then try 3 prompts that should and 2 that should not trigger it.
