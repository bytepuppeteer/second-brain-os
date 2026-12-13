---
name: ai-eval
description: Build and run evaluations for LLM features, prompts, RAG and agents - golden datasets, metrics, LLM-as-judge with checks, regression tracking. LLM 평가, 프롬프트 평가, 벤치마크, 회귀 테스트.
---
# LLM evaluation

1. Golden set: 30-100 real inputs with expected outputs or rubrics; include edge cases and failures seen in logs. Version it (`evals/<name>.jsonl`).
2. Metrics per task: exact/F1 for extraction, rubric scores for generation, pass/fail assertions for format, cost and latency always.
3. LLM-as-judge only with a written rubric, a different model than the one judged, and spot-checked against 10+ human labels.
4. Run every prompt/model change against the set; keep results in a table (`evals/results.csv`) and compare with the previous run.
5. Ship only if quality does not regress beyond the agreed threshold.
