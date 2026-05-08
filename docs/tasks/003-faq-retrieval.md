# Task 003: FAQ Retrieval MVP

## Goal

Replace the placeholder FAQ tool with a lightweight local retrieval flow:

```text
user FAQ / policy question -> search_policy_docs -> local knowledge base retrieval -> answer with citations
```

## Implemented Scope

- Added `PolicyDocHit` schema.
- Added `PolicyRetriever` based on local TF-IDF retrieval.
- Added mixed English / CJK tokenization.
- Loaded normalized knowledge base from:
  - `data/processed/knowledge_base/knowledge_base.v1.jsonl`
- Updated `search_policy_docs` to return:
  - user-facing answer
  - citation hits
- Updated FAQ workflow debug payload with citations.

## Command

```bash
uv run python scripts/seed_demo_db.py
pytest -q
```

## Known Limits

- No vector DB yet.
- No reranker yet.
- No LLM synthesis yet.
- Chinese performance depends on whether relevant Chinese policy documents exist in the knowledge base.
