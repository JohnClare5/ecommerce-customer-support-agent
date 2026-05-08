"""Create and seed the local MVP business database."""

from __future__ import annotations

import sys
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for source_path in [
    "packages/db/src",
    "packages/shared/src",
]:
    sys.path.insert(0, str(ROOT / source_path))

from ecommerce_support_db.models import Base, Order, OrderItem, Product, Refund, Shipment, TicketRecord, User
from ecommerce_support_db.session import SessionLocal, engine


def reset_database() -> None:
    """Drop and recreate all MVP tables."""

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def seed_database() -> None:
    """Insert deterministic demo records."""

    now = datetime.utcnow()
    with SessionLocal() as session:
        users = [
            User(user_id="USER-10001", user_name="李明", vip_level="gold", risk_score=0.1),
            User(user_id="USER-10002", user_name="王芳", vip_level="standard", risk_score=0.2),
            User(user_id="USER-10003", user_name="赵强", vip_level="silver", risk_score=0.4),
        ]
        products = [
            Product(
                product_id="PROD-10001",
                category="electronics",
                title="无线蓝牙耳机",
                sku="SKU-EAR-001",
                price=399.0,
                stock=120,
            ),
            Product(
                product_id="PROD-10002",
                category="home",
                title="智能保温杯",
                sku="SKU-CUP-002",
                price=129.0,
                stock=80,
            ),
            Product(
                product_id="PROD-10003",
                category="appliance",
                title="手持吸尘器",
                sku="SKU-VAC-003",
                price=899.0,
                stock=30,
            ),
        ]
        orders = [
            Order(
                order_id="ORD-10001",
                user_id="USER-10001",
                order_status="shipped",
                payment_status="paid",
                total_amount=399.0,
                created_at=now - timedelta(days=3),
                shipped_at=now - timedelta(days=2),
            ),
            Order(
                order_id="ORD-10002",
                user_id="USER-10002",
                order_status="refund_processing",
                payment_status="paid",
                total_amount=129.0,
                created_at=now - timedelta(days=8),
                shipped_at=now - timedelta(days=7),
                delivered_at=now - timedelta(days=5),
            ),
            Order(
                order_id="ORD-10003",
                user_id="USER-10003",
                order_status="delivered",
                payment_status="paid",
                total_amount=899.0,
                created_at=now - timedelta(days=12),
                shipped_at=now - timedelta(days=10),
                delivered_at=now - timedelta(days=8),
            ),
        ]
        items = [
            OrderItem(
                item_id="ITEM-10001",
                order_id="ORD-10001",
                product_id="PROD-10001",
                quantity=1,
                price=399.0,
            ),
            OrderItem(
                item_id="ITEM-10002",
                order_id="ORD-10002",
                product_id="PROD-10002",
                quantity=1,
                price=129.0,
            ),
            OrderItem(
                item_id="ITEM-10003",
                order_id="ORD-10003",
                product_id="PROD-10003",
                quantity=1,
                price=899.0,
            ),
        ]
        shipments = [
            Shipment(
                shipment_id="SHIP-10001",
                order_id="ORD-10001",
                logistics_no="SF10000001",
                carrier="顺丰速运",
                shipping_status="in_transit",
                latest_tracking_event="包裹已到达深圳转运中心，预计明日派送。",
                updated_at=now - timedelta(hours=5),
            ),
            Shipment(
                shipment_id="SHIP-10002",
                order_id="ORD-10002",
                logistics_no="SF10000002",
                carrier="顺丰速运",
                shipping_status="delivered",
                latest_tracking_event="包裹已签收，签收人为本人。",
                updated_at=now - timedelta(days=5),
            ),
            Shipment(
                shipment_id="SHIP-10003",
                order_id="ORD-10003",
                logistics_no="JD10000003",
                carrier="京东物流",
                shipping_status="delivered",
                latest_tracking_event="包裹已签收，用户反馈商品损坏。",
                updated_at=now - timedelta(days=8),
            ),
        ]
        refunds = [
            Refund(
                refund_id="REF-10002",
                order_id="ORD-10002",
                refund_reason="用户申请退货退款",
                refund_status="under_review",
                amount=129.0,
                requested_at=now - timedelta(days=2),
            )
        ]
        tickets = [
            TicketRecord(
                ticket_id="TICKET-10001",
                user_id="USER-10003",
                order_id="ORD-10003",
                issue_type="damaged_item",
                priority="high",
                ticket_status="open",
                summary="用户反馈手持吸尘器到货后外壳破损，需要售后介入。",
                assigned_team="after_sales",
                created_at=now - timedelta(days=1),
                updated_at=now - timedelta(days=1),
            )
        ]

        session.add_all([*users, *products, *orders, *items, *shipments, *refunds, *tickets])
        session.commit()


def main() -> None:
    """Reset and seed the demo database."""

    reset_database()
    seed_database()
    print("Seeded demo database.")


if __name__ == "__main__":
    main()
