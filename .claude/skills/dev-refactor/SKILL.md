---
name: dev-refactor
description: Behavior-preserving restructuring - extract, rename, split files, remove duplication, simplify. Use when the request is to clean up code without changing what it does. 리팩터링, 코드 정리.
---
# Safe refactor

1. Confirm tests cover the behavior; add characterization tests if not.
2. One transformation per step (rename, extract, move, inline); run tests after each.
3. Keep public interfaces stable unless asked; if they change, list every caller updated.
4. Delete only orphans your change created; list other dead code instead of removing it.
5. Commit per step so any step can be reverted.

Stop if a step needs a behavior change — that is a feature, plan it separately.
