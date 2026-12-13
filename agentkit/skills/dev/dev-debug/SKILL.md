---
name: dev-debug
description: Systematic debugging of failures, crashes, flaky tests, wrong output or performance regressions - reproduce, hypothesize, probe, fix root cause. 디버깅, 오류 원인 분석, 장애.
---
# Systematic debugging

1. **Reproduce** with the shortest command; save it. No repro → gather logs/inputs first.
2. **Read** the actual error and stack top-down; note the first frame in project code.
3. **Hypothesize** one cause at a time; write it down.
4. **Probe** — one log/assert/bisect (`git bisect` for regressions) that can falsify it.
5. **Fix the root cause**, not the symptom; add a regression test (`dev-tdd`).
6. After 2 falsified hypotheses: summarize facts so far, escalate tier or ask.

Forbidden: catch-and-ignore, sleeps to hide races, hard-coded outputs, disabling checks.
Report: cause · evidence · fix · regression test.
