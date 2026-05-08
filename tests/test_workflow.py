from ecommerce_support_agent import run_agent
from ecommerce_support_shared.schemas import Intent


def test_refund_message_routes_to_refund_tool() -> None:
    response = run_agent(session_id="test", message="我的订单 ORD-10001 退款什么时候到账？")

    assert response.intent == Intent.REFUND_RETURN
    assert response.tool_name == "get_refund_status"
    assert response.slots["order_id"] == "ORD-10001"


def test_refund_without_order_id_asks_follow_up() -> None:
    response = run_agent(session_id="test", message="我的退款什么时候到账？")

    assert response.intent == Intent.REFUND_RETURN
    assert response.tool_name is None
    assert response.missing_slots == ["order_id"]


def test_unknown_message_uses_fallback() -> None:
    response = run_agent(session_id="test", message="你好")

    assert response.intent == Intent.OTHER
    assert response.tool_name is None


def test_shipping_with_logistics_no_calls_tool() -> None:
    response = run_agent(session_id="test", message="帮我查一下物流 SF123456789")

    assert response.intent == Intent.SHIPPING_STATUS
    assert response.tool_name == "get_shipping_status"
    assert response.slots["logistics_no"] == "SF123456789"


def test_complaint_creates_ticket() -> None:
    response = run_agent(session_id="test", message="订单 ORD-10001 商品损坏，我要投诉")

    assert response.intent == Intent.COMPLAINT_DISPUTE
    assert response.tool_name == "create_support_ticket"
    assert response.requires_human is True


def test_faq_returns_citations() -> None:
    response = run_agent(session_id="test", message="refund policy")

    assert response.intent == Intent.FAQ_POLICY
    assert response.tool_name == "search_policy_docs"
    assert response.debug["tool_result"]["citations"]
