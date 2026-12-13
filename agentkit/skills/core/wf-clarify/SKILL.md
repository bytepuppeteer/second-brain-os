---
name: wf-clarify
description: Pin down intent before expensive work - ambiguous requests, new features, documents, multi-step tasks. Asks only questions whose answers change the result. 요구사항 정리, 의도 확인, 브레인스토밍.
---
# Clarify intent

1. Restate the goal in one sentence and list what "done" looks like (3-5 checkable bullets).
2. Classify unknowns:
   - **Cheap to guess** (easy to redo) → pick the sensible default, state it in one line, continue.
   - **Expensive to guess** (hard to undo, many files, external effects, cost) → ask.
3. Ask at most 3 questions at once, each with a recommended default, multiple-choice when possible.
4. If a simpler approach meets the goal, offer it before starting.
5. Play back the agreed scope in 3 lines, then hand off to `wf-plan` (large) or start (small).

Never ask about things readable from the repo, files or earlier messages.
