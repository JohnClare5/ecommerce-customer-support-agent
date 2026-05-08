from ecommerce_support_agent import run_agent


def test_refund_follow_up_uses_pending_intent() -> None:
    session_id = "test-refund-follow-up"

    first = run_agent(session_id=session_id, message="帮我查一下退款")
    second = run_agent(session_id=session_id, message="ORD-10002")

    assert first.missing_slots == ["order_id"]
    assert second.tool_name == "get_refund_status"
    assert second.slots["order_id"] == "ORD-10002"
    assert "under_review" in second.answer


def test_shipping_follow_up_uses_pending_intent() -> None:
    session_id = "test-shipping-follow-up"

    first = run_agent(session_id=session_id, message="查物流")
    second = run_agent(session_id=session_id, message="SF10000001")

    assert first.missing_slots == ["order_id_or_logistics_no"]
    assert second.tool_name == "get_shipping_status"
    assert second.slots["logistics_no"] == "SF10000001"
    assert "in_transit" in second.answer


def test_isolated_order_id_without_pending_state_uses_order_status() -> None:
    response = run_agent(session_id="test-isolated-order", message="ORD-10002")

    assert response.tool_name == "get_order_status"


def test_pending_state_cleared_after_success() -> None:
    session_id = "test-clear-after-success"

    run_agent(session_id=session_id, message="帮我查一下退款")
    run_agent(session_id=session_id, message="ORD-10002")
    response = run_agent(session_id=session_id, message="ORD-10001")

    assert response.tool_name == "get_order_status"
