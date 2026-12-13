---
description: Test rules, applied when editing or running tests.
paths:
  - "tests/**"
  - "**/*{test,spec}*.*"
---
- A behavior change needs a test that fails before the change and passes after.
- Never delete, skip or loosen a test to make it pass; report the conflict instead.
- Run the narrowest target first, the full suite once at the end.
