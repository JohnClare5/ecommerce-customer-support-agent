# Task 005: API and Streamlit Demo Polish

## Goal

Make the MVP easy to demonstrate by exposing examples, session state, tool metadata, and FAQ citations in the UI.

## Implemented Scope

- Added API endpoint:
  - `GET /demo/examples`
  - `GET /sessions/{session_id}`
  - `DELETE /sessions/{session_id}`
- Rebuilt Streamlit demo UI with:
  - curated prompt buttons
  - visible session id and user id controls
  - pending session state panel
  - chat transcript
  - intent / tool / missing slot / human escalation metrics
  - debug JSON payload
  - FAQ citations display
- Added API smoke tests.

## Run

```bash
uv run python scripts/seed_demo_db.py
uv run uvicorn ecommerce_support_api.main:app --host 0.0.0.0 --port 8000
uv run streamlit run apps/frontend/streamlit_app.py --server.port 8501
```

## Demo Flow

1. Click `退款追问`.
2. Assistant asks for an order id.
3. Type `ORD-10002`.
4. Assistant inherits the pending refund intent and returns the refund status.
