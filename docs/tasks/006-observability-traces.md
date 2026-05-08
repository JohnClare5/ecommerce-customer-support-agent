# Task 006: Observability / Trace MVP

## Goal

Persist one lightweight execution trace for each `/chat` turn so routing, tool use, slot extraction, FAQ citations, and latency can be inspected after the fact.

## Implemented Scope

- Added `TraceRecord` schema.
- Added `chat_traces` table.
- Added `TraceRepository`.
- `/chat` now records:
  - session id
  - user id
  - message
  - intent
  - tool name
  - slots
  - missing slots
  - human escalation flag
  - answer preview
  - FAQ citations
  - latency
- `/chat` response now includes `trace_id`.
- Added trace APIs:
  - `GET /traces`
  - `GET /traces/{trace_id}`
- Streamlit now displays trace id for assistant turns.

## Run

```bash
uv run python scripts/seed_demo_db.py
pytest -q
```

## Known Limits

- Trace storage is SQLite-backed in local MVP mode.
- No trace export or dashboard yet.
- No aggregate metrics endpoint yet.
