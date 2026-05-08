# Task 004: Session State / Multi-turn Slot Carryover

## Goal

Support the first multi-turn customer support loop:

```text
missing slot follow-up -> user provides id -> inherit pending intent -> execute original tool
```

## Implemented Scope

- Added `SessionState` schema.
- Added `support_sessions` table.
- Added `SessionRepository`.
- Added session helper module in `packages/agent`.
- Workflow now:
  - saves pending intent and slots during follow-up
  - inherits pending intent when the next message only contains a slot
  - clears pending state after successful tool, FAQ, escalation, or fallback completion

## Supported Examples

```text
Q1: 帮我查一下退款
A1: 请提供订单号...
Q2: ORD-10002
A2: 订单 ORD-10002 的退款状态为 under_review...
```

```text
Q1: 查物流
A1: 请提供订单号或物流单号...
Q2: SF10000001
A2: 顺丰速运 SF10000001 当前状态为 in_transit...
```

## Known Limits

- Only one pending task is stored per session.
- No conversation summary or long-term memory.
- Pending state has no expiration policy yet.
