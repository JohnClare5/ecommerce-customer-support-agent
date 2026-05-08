from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from ecommerce_support_db.models import Base, Order, Refund, Shipment, User
from ecommerce_support_db.repository import BusinessRepository


def make_repo() -> BusinessRepository:
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    session_factory = sessionmaker(bind=engine)
    session = session_factory()
    session.add(User(user_id="USER-1", user_name="Test User"))
    session.add(
        Order(
            order_id="ORD-1",
            user_id="USER-1",
            order_status="shipped",
            payment_status="paid",
            total_amount=99.0,
        )
    )
    session.add(
        Shipment(
            shipment_id="SHIP-1",
            order_id="ORD-1",
            logistics_no="SF1",
            carrier="顺丰速运",
            shipping_status="in_transit",
            latest_tracking_event="包裹运输中。",
        )
    )
    session.add(
        Refund(
            refund_id="REF-1",
            order_id="ORD-1",
            refund_reason="测试退款",
            refund_status="under_review",
            amount=99.0,
        )
    )
    session.commit()
    return BusinessRepository(session)


def test_get_order_status_from_db() -> None:
    result = make_repo().get_order_status("ORD-1")

    assert result.status == "shipped"
    assert result.payment_status == "paid"


def test_get_shipping_status_by_logistics_no() -> None:
    result = make_repo().get_shipping_status(logistics_no="SF1")

    assert result.order_id == "ORD-1"
    assert result.carrier == "顺丰速运"


def test_get_refund_status_from_db() -> None:
    result = make_repo().get_refund_status("ORD-1")

    assert result.refund_status == "under_review"
    assert result.amount == 99.0


def test_create_support_ticket_writes_db() -> None:
    ticket = make_repo().create_support_ticket(
        user_id="USER-1",
        order_id="ORD-1",
        summary="商品损坏",
        priority="high",
    )

    assert ticket.ticket_id.startswith("TICKET-")
    assert ticket.ticket_status == "created"


def test_order_not_found() -> None:
    result = make_repo().get_order_status("ORD-MISSING")

    assert result.status == "not_found"
