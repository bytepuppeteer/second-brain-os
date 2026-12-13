---
name: ai-model-select
description: Choose an LLM or ML model for a feature - API vs open weights (Hugging Face), quality, latency, cost, license, privacy - decided by a small eval, not by leaderboards. AI 모델 선택, 오픈소스 모델, LLM 비교, 로컬 모델.
---
# Model selection

1. Requirements: task, languages (Korean?), max latency, monthly volume, budget, data-privacy limits (can data leave?), license needs.
2. Shortlist 3-4 candidates: one frontier API, one cheaper API tier, one or two open-weight models (Hugging Face Hub: check license, size, context length, last update).
3. Run the same eval set (`ai-eval`) on each; record quality, p50/p95 latency, cost per 1k requests (computed by code).
4. Decision table + recommendation; note routing option (cheap model first, escalate on low confidence).
Training/fine-tuning or Hub workflows → install the official `huggingface/skills` pack rather than improvising.
