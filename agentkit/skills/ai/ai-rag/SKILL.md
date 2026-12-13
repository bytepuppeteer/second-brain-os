---
name: ai-rag
description: Design or debug retrieval-augmented generation - chunking, embeddings, hybrid search, reranking, citations, retrieval evaluation. RAG, 검색 증강 생성, 임베딩, 벡터 검색, 사내 문서 챗봇.
---
# RAG

1. Measure retrieval separately from generation: recall@k on 30+ question→source pairs before tuning prompts.
2. Chunk by document structure (headings/sections), keep source + position metadata; start ~300-800 tokens with small overlap, then tune by recall.
3. Hybrid search (keyword + vector) beats either alone on names, codes and Korean compound words; add a reranker if recall@20 is high but recall@5 is low.
4. Answer only from retrieved text, cite chunk sources, and say "not found" when retrieval is empty.
5. Re-index on document change; log query, retrieved ids and answer for debugging (mask personal data).
