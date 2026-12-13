---
description: Database migration and SQL rules.
paths:
  - "**/migrations/**"
  - "**/*.sql"
---
- Every migration must be reversible and safe to re-run.
- Parameterize queries; no string-built SQL.
- Large-table changes: add columns nullable first, backfill in batches, then constrain.
