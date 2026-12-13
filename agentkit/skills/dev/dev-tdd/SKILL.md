---
name: dev-tdd
description: Test-driven implementation of a feature or bug fix - red, green, refactor with the smallest passing change. Use when writing or changing behavior in code. 기능 구현, 버그 수정, 테스트 먼저.
---
# TDD loop

1. **Red** — write one test for the next behavior; run it; confirm it fails for the expected reason.
2. **Green** — smallest change that passes. No extra features.
3. **Refactor** — clean up only code you touched; tests stay green.
4. Repeat per behavior. Run the narrow test target each loop, the full suite at the end.

Bug fix: first a test that reproduces the bug, then the fix.
Can't test it (UI, infra)? Write the manual check as numbered steps and run them.
Never weaken, skip or delete a test to get green.
