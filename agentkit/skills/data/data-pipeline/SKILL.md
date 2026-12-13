---
name: data-pipeline
description: Build ETL pipelines and automation jobs - extract, validate, transform, load, schedule, alert. ETL, 데이터 파이프라인, 배치 자동화, API 수집.
---
# Pipeline / automation job

1. Extract with retries, rate limits and structured (JSON) logs; prefer official APIs to scraping.
2. Validate schema and fail fast.
3. Transform with pure, unit-tested functions.
4. Load idempotently (upsert); safe to re-run for one day/partition.
5. Report rows in/out, rejects, runtime; alert on failure.
Secrets from env/config, never in code. Document how to rerun a single partition.
