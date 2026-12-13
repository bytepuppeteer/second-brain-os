---
name: ops-log-triage
description: Find and fix recurring agent or application errors from logs - cluster, rank, root-cause, prevent. 로그 분석, 오류 분류, 반복 오류 수정.
---
# Log triage

1. Query: `sqlite3 logs/agent_logs.sqlite "select tool, tool_name, count(*) n from events where error is not null group by 1,2 order by n desc limit 10"`.
2. Take the top cluster; read 3 raw examples; state the root cause.
3. Fix at the right layer: code bug → `dev-debug`; agent habit → one line in AGENTS.md or a skill; risky command → `agentkit/policy.json`; slow/noisy command → allow-list or output trimming.
4. Record the before count; re-check after a week.
