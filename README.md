# E-commerce Customer Support Agent

**E-commerce Customer Support Agent** is a production-style intelligent agent platform for e-commerce customer service and after-sales collaboration.

It is designed to go beyond a simple FAQ chatbot by connecting natural-language customer requests with knowledge retrieval, structured business tools, risk-aware escalation, ticket workflows, memory, analytics, and evaluation traces.

## Overview

The system supports typical e-commerce support scenarios:

- FAQ and policy Q&A
- Order status lookup
- Shipping and tracking lookup
- Refund and return handling
- Complaint and dispute escalation
- Support ticket creation and workflow management
- Multi-turn slot filling
- Customer/session memory
- Operational analytics and NL2SQL-style business questions
- Trace logging, regression evaluation, and observability

The core design goal is to build a reliable **graph-based, tool-using agent harness** for real customer support workflows, not a prompt-only chatbot demo.

## Architecture

```text
User
  -> Interaction Layer
  -> Agent Harness Layer
  -> Memory & Knowledge Layer
  -> Data & Tool Layer
  -> Verification / Guardrails
  -> Observability & Evaluation
```

### Interaction Layer

- FastAPI backend
- Streamlit demo frontend
- Customer-facing chat entrypoint
- Support-team workflow entrypoint

### Agent Harness Layer

- LangGraph workflow orchestration
- Intent routing
- Risk routing
- Slot extraction
- Tool dispatch
- Missing-slot follow-up
- Response synthesis
- Human escalation control

### Memory & Knowledge Layer

- Session state
- Working memory
- Episodic memory
- Semantic memory
- FAQ / policy / SOP retrieval
- Historical ticket retrieval

### Data & Tool Layer

- Customer, order, product, shipment, refund, and ticket database
- Typed tool interfaces
- Ticket workflow tools
- Analytics / metrics tools
- Safe SQL / NL2SQL execution path

### Observability & Evaluation

- Per-turn trace logging
- Tool-call traces
- Retrieval citations
- Router and slot evaluation
- Regression test cases
- Offline benchmark reports

## Key Features

### FAQ / Policy Retrieval

The agent retrieves grounded answers from normalized FAQ, policy, SOP, and after-sales documents, returning citations and confidence signals.

### Business Tool Calling

The system exposes typed tools such as:

- `get_order_status(order_id)`
- `get_shipping_status(order_id=None, logistics_no=None)`
- `get_refund_status(order_id)`
- `create_support_ticket(user_id, order_id, summary, priority)`
- `update_ticket(ticket_id, fields)`
- `escalate_to_human(ticket_id, reason)`

Tool outputs are structured and converted into customer-facing explanations.

### Multi-turn Support Flow

The agent can ask targeted follow-up questions when required fields are missing.

Example:

```text
User: I want to check my refund.
Agent: Please provide your order ID.
User: ORD-10002
Agent: Your refund for order ORD-10002 is currently under review...
```

### Risk-aware Escalation

The risk router detects signals such as complaints, damaged items, legal threats, public exposure threats, high-value disputes, and repeated unresolved issues.

High-risk cases are automatically escalated to human support and converted into high-priority tickets.

### Ticket Workflow

The platform supports ticket creation, lookup, update, escalation, assignment, and status tracking.

### Analytics

The system supports business-facing analytical questions, such as refund rate, complaint volume, delayed shipment ratio, and issue distribution, using controlled analytics tools and safe query execution.

### Trace and Evaluation

Each chat turn records structured traces including:

- input message
- predicted intent
- risk level
- extracted slots
- selected tool
- tool result
- citations
- final answer
- latency

These traces support debugging, regression evaluation, and iterative improvement.

## Repository Structure

```text
.
├── apps/
│   ├── api/                  # FastAPI backend
│   └── frontend/             # Streamlit demo frontend
├── packages/
│   ├── agent/                # LangGraph workflow, routing, risk, retrieval, tools
│   ├── data_pipeline/        # Dataset normalization and validation
│   ├── db/                   # SQLAlchemy models and repositories
│   └── shared/               # Shared schemas, config, utilities
├── data/
│   ├── raw/                  # Raw datasets, ignored by Git
│   ├── processed/            # Normalized corpus outputs, ignored by Git
│   └── eval/                 # Evaluation cases and reports
├── docs/                     # Architecture, data specs, roadmap, task notes
├── scripts/                  # Data, seed, evaluation, and maintenance scripts
├── tests/                    # Smoke tests and regression tests
├── docker/                   # Local service orchestration
├── AGENTS.md
├── pyproject.toml
└── uv.lock
```

## Quick Start

Install dependencies:

```bash
uv sync
```

Create local demo data:

```bash
uv run python scripts/seed_demo_db.py
```

Start the API server:

```bash
PYTHONPATH=apps/api/src:packages/agent/src:packages/db/src:packages/data_pipeline/src:packages/shared/src \
uv run uvicorn ecommerce_support_api.main:app --host 0.0.0.0 --port 8000
```

Start the demo UI:

```bash
PYTHONPATH=apps/api/src:packages/agent/src:packages/db/src:packages/data_pipeline/src:packages/shared/src \
uv run streamlit run apps/frontend/streamlit_app.py --server.port 8501
```

Open:

- API docs: `http://localhost:8000/docs`
- Streamlit demo: `http://localhost:8501`

## Example Requests

```text
What is your refund policy?
Where is my order ORD-10001?
Track shipment SF10000001.
What is the refund status for ORD-10002?
Order ORD-10003 arrived damaged. I want to file a complaint.
Show refund rate in the last 7 days.
```

Example API call:

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"session_id":"demo","user_id":"USER-10003","message":"Track shipment SF10000001"}'
```

## Data Pipeline

The project uses a standardized internal data layer.

Raw datasets are stored under:

```text
data/raw/
```

Normalized outputs are stored under:

```text
data/processed/
├── knowledge_base/
├── conversation_cases/
├── tool_eval/
└── db_seed/
```

Example dataset download:

```bash
export HF_ENDPOINT=https://hf-mirror.com
uv run python scripts/download_raw_datasets.py \
  --dataset dltdojo/ecommerce-faq-chatbot-dataset \
  --output data/raw/faq/dltdojo_ecommerce_faq
```

Normalize corpus:

```bash
uv run python scripts/normalize_corpus.py
```

## Evaluation

Run tests:

```bash
uv run pytest -q
```

Run router and slot evaluation:

```bash
uv run python scripts/evaluate_router.py
```

Evaluation covers:

- intent routing
- slot extraction
- tool selection
- retrieval quality
- ticket workflow
- multi-turn behavior
- trace integrity

## Configuration

Environment variables are defined in `.env.example`.

```bash
APP_NAME="E-commerce Customer Support Agent"
APP_ENV=local
LOG_LEVEL=INFO
DATABASE_URL=sqlite:///./data/dev/ecommerce_support.db
API_BASE_URL=http://localhost:8000
```

SQLite is used for local development. PostgreSQL is supported through SQLAlchemy-compatible database URLs.

## Git and Data Policy

The repository excludes runtime and large generated artifacts:

- virtual environments
- raw datasets
- processed corpora
- local databases
- model weights
- vector indexes
- cache files
- logs

Only source code, scripts, documentation, tests, and lightweight placeholders are intended to be committed.

## Roadmap

- Production PostgreSQL deployment
- Docker Compose local stack
- Vector retrieval with pgvector or Qdrant
- Reranker and grounded answer verification
- LLM-based router and tool calling
- Human support dashboard
- Long-term memory and memory compaction
- Analytics / NL2SQL workflow
- Regression benchmark dashboard
- Role-based access control

## License

This project is intended for research, portfolio, and prototype development. Add a license file before production or public reuse.
