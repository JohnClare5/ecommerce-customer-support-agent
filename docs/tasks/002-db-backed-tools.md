# Task 002: DB-backed Business Tools

## Goal

Replace MVP tool stubs with database-backed business tools for the first real business loop:

```text
user query -> router -> slot extraction -> database query/write -> structured result -> answer
```

## Implemented Scope

- Added SQLAlchemy models:
  - `users`
  - `products`
  - `orders`
  - `order_items`
  - `shipments`
  - `refunds`
  - `tickets`
- Added `BusinessRepository` for database operations.
- Added local SQLite default:
  - `sqlite:///./data/dev/ecommerce_support.db`
- Added deterministic seed script:
  - `scripts/seed_demo_db.py`
- Replaced tool stubs for:
  - `get_order_status`
  - `get_shipping_status`
  - `get_refund_status`
  - `create_support_ticket`

## Demo Commands

```bash
uv run python scripts/seed_demo_db.py
```

Example messages after seeding:

```text
我的订单 ORD-10001 现在什么状态？
帮我查一下物流 SF10000001
订单 ORD-10002 退款进度怎么样？
订单 ORD-10003 商品损坏，我要投诉
```

## Known Limits

- No Alembic migration workflow yet.
- PostgreSQL remains supported by URL, but this task validates SQLite first.
- FAQ retrieval is still a placeholder.
- Session-level slot carryover is not implemented yet.
