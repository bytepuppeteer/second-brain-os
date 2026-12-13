---
name: dev-git-pr
description: Commit messages, branch hygiene and pull request descriptions. Use when committing, opening or updating a PR. 커밋 메시지, PR 작성, 브랜치.
---
# Commits and PRs

Commit: `<type>(<scope>): <imperative summary ≤ 72 chars>` — types: feat fix refactor test docs chore perf.
Body (optional): why, not what. One logical change per commit.

Branch: `<type>/<short-topic>`; never commit directly to main/prod branches.

PR description
```
## Why
## What changed (bullets, user-visible first)
## How verified (commands + results, screenshots for UI)
## Risk & rollback
```
Before pushing: tests green, no secrets, diff contains only this change.
