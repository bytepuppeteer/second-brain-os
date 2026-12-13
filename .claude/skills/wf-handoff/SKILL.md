---
name: wf-handoff
description: Write a compact handoff note so work can continue in a fresh session (/clear) instead of an expensive long context. Use at natural breakpoints or when context is above ~60%. 세션 인계, 컨텍스트 정리.
disable-model-invocation: true
---
# Handoff

Write `HANDOFF.md` (overwrite), max 25 lines:

```
## Goal
## Done (with evidence: commits, files, checks)
## In progress (exact next step + file:line)
## Decisions made (and why, one line each)
## Open questions / blockers
## How to resume: <first command or file to read>
```

Then tell the user: start a new session and say "Read HANDOFF.md and continue".
Do not paste logs or code into the note; point to paths.
