from ecommerce_support_agent.slots import extract_slots, validate_slots
from ecommerce_support_shared.schemas import Intent


def test_extract_order_id() -> None:
    slots = extract_slots("Please check order #ORD-47172")

    assert slots["order_id"] == "ORD-47172"


def test_extract_logistics_no() -> None:
    slots = extract_slots("物流单号 SF123456789 到哪了？")

    assert slots["logistics_no"] == "SF123456789"


def test_shipping_accepts_logistics_no_without_order_id() -> None:
    slot_state = validate_slots(Intent.SHIPPING_STATUS, {"logistics_no": "SF123456789"})

    assert slot_state.missing_slots == []


def test_refund_requires_order_id() -> None:
    slot_state = validate_slots(Intent.REFUND_RETURN, {})

    assert slot_state.missing_slots == ["order_id"]
