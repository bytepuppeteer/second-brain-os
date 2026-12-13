---
name: dev-code-review
description: Review a diff or PR for bugs, security, data safety, performance and maintainability with concrete failure scenarios. 코드 리뷰, PR 검토.
---
# Code review

Scope: `git diff <base>...HEAD` plus code it directly calls.

Order (stop and report criticals first)
1. Behavior bugs — edge cases: empty, null, max, unicode, timezone, concurrency.
2. Security — see `dev-security-review` for the checklist.
3. Data safety — migrations reversible, transactions, idempotency.
4. Performance — N+1, unbounded memory/loops, missing index.
5. Maintainability — naming, duplication, tests for the change.

Each finding: `path:line` | critical/high/medium/low | input → wrong result | fix.
Skip style a formatter or linter enforces. Mark unproven concerns "needs verification".
End with: risk level and merge verdict.
