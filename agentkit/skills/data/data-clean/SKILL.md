---
name: data-clean
description: Clean and reshape tabular data reproducibly - types, missing values, duplicates, joins, Excel quirks. 데이터 정제, 엑셀 정리, 데이터 변환.
---
# Clean data

- Raw is read-only: `data/raw/` → script → `data/processed/`.
- One function per transformation; log rows in/out and rejects per step.
- Decide missing-value handling explicitly per column (drop / fill / flag) and record why.
- Joins: check key uniqueness first; report unmatched rows.
- Excel: watch merged headers, hidden rows, dates stored as numbers, thousand separators.
