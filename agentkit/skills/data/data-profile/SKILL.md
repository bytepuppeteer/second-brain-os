---
name: data-profile
description: Profile a dataset before using it - shape, types, nulls, duplicates, ranges, samples. Use first on any new CSV, Excel, JSON, parquet or DB table. 데이터 프로파일링, 데이터 탐색, 품질 점검.
---
# Profile data

Load with code (pandas/polars; DuckDB for > 1 GB) and write `profile.md`:
- rows × columns, dtypes, null % per column, duplicate rows/keys
- numeric min/median/max, top values for categoricals, date ranges
- 5 sample rows (mask personal data)
- suspected issues (mixed types, impossible values, encoding)
Never eyeball numbers; print them.
