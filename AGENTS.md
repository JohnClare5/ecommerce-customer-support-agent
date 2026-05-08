# AGENTS.md

## Project Overview

This repository contains an iterative implementation of an e-commerce customer support and after-sales collaborative agent system.

Project name:

- Chinese: 电商客服与售后协同智能体系统
- English: E-commerce Customer Support Agent
- Repository: `ecommerce-customer-support-agent`

The goal is to build a production-style MVP agent system for e-commerce customer support scenarios, not a generic chatbot demo.

The system should support these core scenarios:

- FAQ / policy Q&A
- order status lookup
- shipping status lookup
- refund status lookup
- support ticket creation / escalation

This repository is developed iteratively. Always respect the current task scope.

## Current Project Stage

Current stage: MVP

The MVP should include:

- FastAPI backend
- LangGraph-based agent workflow skeleton
- PostgreSQL business database integration
- FAQ / policy retrieval pipeline
- order / shipping / refund tool interfaces
- ticket creation flow
- basic Streamlit demo frontend

The MVP should not include yet:

- long-term memory compaction
- NL2SQL analytics
- advanced risk control
- multi-model routing
- production deployment infra
- complex auth / RBAC

## Architecture Principles

1. Harness-first: prefer explicit orchestration over prompt-only logic.
2. Graph-first: prefer explicit workflow nodes and state transitions.
3. Structured IO: use typed schemas and explicit models.
4. Modular design: keep API, agent workflow, data processing, and shared schemas separate.
5. Iterative development: build the smallest runnable version for each round.

## Expected Repository Structure

```text
.
├── README.md
├── AGENTS.md
├── docs/
│   ├── architecture.md
│   ├── data_spec.md
│   ├── roadmap.md
│   └── tasks/
├── apps/
│   ├── api/
│   └── frontend/
├── packages/
│   ├── agent/
│   ├── data_pipeline/
│   ├── db/
│   └── shared/
├── data/
│   ├── raw/
│   ├── processed/
│   └── eval/
├── scripts/
├── tests/
└── docker/
```

## Coding Standards

- Use type hints everywhere reasonable.
- Prefer small, composable modules.
- Add docstrings for public functions and core classes.
- Keep business logic out of route handlers.
- Use environment variables for configuration.
- Update `.env.example` when adding new config.
- Avoid hardcoding local absolute paths.
- Keep logging explicit and useful.
- Prefer stub implementations over fake complexity.

## MVP Scope Reminder

Near-term objective:

```text
user query -> intent/router -> FAQ retrieval or business tool call -> response synthesis -> optional ticket creation
```

Everything else is secondary until this flow works.
