---
name: wf-verify
description: Evidence check before claiming any task is done - code, documents, data, research. Runs tests, recomputes numbers, opens sources. 완료 전 검증, 검수, 셀프 리뷰.
---
# Verify before "done"

Produce evidence, not assurances:

| Work | Evidence to show |
|---|---|
| Code | test + lint + type-check commands and their pass lines |
| Numbers | the script/formula that recomputes them and its output |
| Facts | each claim → opened source link + date |
| Documents | requirement checklist with each item ticked or deferred |

Then:
1. Re-read the original request; list anything unaddressed.
2. Check for leftovers: debug prints, TODOs, secrets, unrelated diffs.
3. Non-trivial or high-stakes work → ask the `verifier` subagent (it has not seen your reasoning).
4. Report: what changed · how verified · what remains. Max 6 lines.
