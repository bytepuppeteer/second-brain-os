---
name: wf-plan
description: Break work into small verifiable tasks before executing - features over 3 files, migrations, long documents, research projects. Produces a numbered plan with a check per step. 작업 계획, 단계 분해.
---
# Plan

Write the plan to `plans/<topic>.md` (or the reply if short):

```
Goal: <one sentence>        Done when: <checks>
1. <task, 2-5 min> — files: <paths> — check: <command or criterion>   [mechanical|judgment]
2. ...
Risks: <max 3>   Open questions: <max 3>
```

Rules
- Each task leaves the project in a working state and has its own check.
- Order by dependency; put the riskiest unknown first (spike it).
- Mark `mechanical` tasks for a cheap subagent (`fast-worker`); keep `judgment` tasks in the main session.
- YAGNI: drop anything not needed for "done".
- Re-plan when a check fails twice, instead of patching blindly.
