---
name: ops-cost-report
description: Run and read the agent cost, token, cache and error report across Claude Code, Codex and Antigravity, and pick one improvement. 에이전트 비용 리포트, 토큰 사용량, 캐시 분석.
disable-model-invocation: true
---
# Cost report

1. `python3 tools/report/cost_report.py --days 7` (add `--by experiment` for A/B runs).
2. Read `logs/reports/report-*.md`: spend by tool/model, cache ratio, error hotspots, routing suggestions.
3. Pick ONE change with the largest expected effect; note the metric to compare next week.
