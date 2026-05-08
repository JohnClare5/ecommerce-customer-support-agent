# Task 007: Risk Router and Ticket Workflow MVP

## Goal

Prioritize end-to-end project completion by adding a minimal risk control and ticket workflow layer.

## Implemented Scope

- Added rule-based `assess_risk`.
- Added `RiskLevel` and risk fields on `ChatResponse`.
- High / medium risk messages route to ticket escalation.
- High-risk cases create high-priority tickets assigned to `human_support`.
- Added ticket APIs:
  - `GET /tickets`
  - `GET /tickets/{ticket_id}`
  - `PATCH /tickets/{ticket_id}`
  - `POST /tickets/{ticket_id}/escalate`
- Streamlit displays risk level and reasons.

## Demo Message

```text
订单 ORD-10003 商品坏了，我要投诉到媒体曝光
```

Expected behavior:

- intent: `complaint_dispute`
- risk: `high`
- tool: `create_support_ticket`
- priority: `high`

## Known Limits

- Risk detection is rule-based only.
- No operator dashboard yet.
- Ticket assignment is a simple field update, not a full workflow engine.
