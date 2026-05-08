# Task 001: Router, Slot Extraction, and Tool Evaluation

## Goal

Build the first control-plane loop for the MVP agent harness:

```text
user message -> intent router -> slot extraction -> slot validation -> tool or follow-up
```

## Implemented Scope

- Extended `ChatResponse` with `slots`, `missing_slots`, and `debug`.
- Added `SlotState`, `ToolEvalCase`, and `ToolEvalResult` schemas.
- Added rule-based slot extraction for:
  - `order_id`
  - `logistics_no`
- Added required-slot validation:
  - order status requires `order_id`
  - refund status requires `order_id`
  - shipping status requires either `order_id` or `logistics_no`
- Added LangGraph nodes:
  - `slot_extraction`
  - `slot_validation`
  - `follow_up`
- Updated business tool nodes to receive extracted slots.
- Added `scripts/evaluate_router.py` for tool routing and parameter extraction evaluation.

## Current Evaluation

Command:

```bash
uv run python scripts/evaluate_router.py
```

Current result on `data/processed/tool_eval/tool_eval.v1.jsonl`:

```json
{
  "total": 400,
  "tool_correct": 306,
  "param_correct": 373,
  "tool_accuracy": 0.765,
  "param_accuracy": 0.9325
}
```

## Test Status

```text
pytest -q
14 passed, 1 warning
```

## Known Limits

- Router is still rule-based, so ambiguous cases remain imperfect.
- Slot extraction only handles simple explicit IDs.
- Missing-slot follow-up is single-turn only; session-level slot carryover is not implemented yet.
- Business tools are still stubbed and do not query PostgreSQL yet.

## Next Recommended Task

Implement DB-backed business tools:

- create SQLAlchemy models for users, orders, shipments, refunds, and tickets
- generate deterministic seed data
- implement repository methods
- replace tool stubs with DB-backed lookups and ticket creation
