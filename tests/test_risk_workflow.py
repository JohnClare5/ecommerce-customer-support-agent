from ecommerce_support_agent import run_agent
from ecommerce_support_shared.schemas import Intent, RiskLevel


def test_high_risk_complaint_creates_high_priority_ticket() -> None:
    response = run_agent(
        session_id="test-high-risk",
        user_id="USER-10003",
        message="订单 ORD-10003 商品坏了，我要投诉到媒体曝光",
    )

    assert response.intent == Intent.COMPLAINT_DISPUTE
    assert response.risk_level == RiskLevel.HIGH
    assert response.requires_human is True
    assert response.tool_name == "create_support_ticket"
    assert response.debug["tool_result"]["priority"] == "high"


def test_medium_risk_damage_creates_ticket() -> None:
    response = run_agent(
        session_id="test-medium-risk",
        user_id="USER-10003",
        message="订单 ORD-10003 商品损坏",
    )

    assert response.risk_level == RiskLevel.MEDIUM
    assert response.tool_name == "create_support_ticket"
