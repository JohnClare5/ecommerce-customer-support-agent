# Architecture

## 1. Project Goal

Build an e-commerce customer support and after-sales collaborative agent system that supports:

- FAQ / policy Q&A
- order lookup
- shipping lookup
- refund lookup
- ticket escalation

The project is positioned as a production-style agent MVP rather than a generic document QA demo.

## 2. High-Level Architecture

### Interaction Layer

Initial implementation:

- FastAPI backend endpoints
- Streamlit demo UI

Responsibilities:

- chat input/output
- session lifecycle boundary
- frontend integration
- escalation entrypoint

### Agent Harness Layer

Initial implementation:

- LangGraph workflow skeleton
- router node
- FAQ node
- order node
- shipping node
- refund node
- escalation node

Responsibilities:

- intent routing
- slot extraction
- tool dispatch
- response synthesis
- fallback behavior

### Memory & Knowledge Layer

Initial implementation:

- session-local state only
- FAQ / policy knowledge base boundary
- no long-term memory

### Data & Tool Layer

Initial implementation:

- PostgreSQL integration boundary
- typed internal tool wrappers
- repository interfaces for business data

## 3. MVP Flow

```text
receive query
  -> classify route / intent
  -> extract required slots
  -> call FAQ retrieval or business tool
  -> synthesize response
  -> optionally create ticket
  -> update session state
```

## 4. Package Responsibilities

- `apps/api`: FastAPI app and route handlers. Route handlers should stay thin.
- `apps/frontend`: Streamlit demo frontend for rapid MVP interaction.
- `packages/agent`: LangGraph workflow, router logic, state definitions, response synthesis.
- `packages/data_pipeline`: raw dataset conversion, normalization, seed generation.
- `packages/db`: database models, repository layer, seed scripts, DB utilities.
- `packages/shared`: shared Pydantic schemas, config, logging utilities.

## 5. Tool Interfaces

Initial typed internal tool boundaries:

- `search_policy_docs(query)`
- `get_order_status(order_id)`
- `get_shipping_status(order_id=None, logistics_no=None)`
- `get_refund_status(order_id)`
- `create_support_ticket(user_id, order_id, summary, priority)`

These should return structured outputs, not free-form text.
