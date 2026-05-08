"""Rule-based MVP router."""

from ecommerce_support_shared.schemas import Intent


def is_slot_only_message(message: str) -> bool:
    """Return whether a message is mainly an identifier provided as a missing slot."""

    text = message.strip().lower()
    if not text:
        return False
    return text.startswith(("ord-", "order-", "sf", "jd", "trk", "track", "ship"))


def route_intent(message: str) -> Intent:
    """Route a user message to an MVP intent using transparent keyword rules."""

    text = message.lower()
    if any(keyword in text for keyword in ["政策", "规则", "faq", "policy", "rule", "how do i", "how can i"]):
        return Intent.FAQ_POLICY
    if any(keyword in text for keyword in ["人工", "客服", "human", "agent", "representative", "someone", "chat with"]):
        return Intent.COMPLAINT_DISPUTE
    if any(keyword in text for keyword in ["payment", "paid", "charged", "double charge", "invoice", "transaction"]):
        return Intent.FAQ_POLICY
    if any(
        keyword in text
        for keyword in [
            "投诉",
            "ticket",
            "complaint",
            "escalate",
            "damaged",
            "smashed",
            "stopped working",
            "missing",
            "wrong item",
            "quality",
            "unacceptable",
            "dissatisfaction",
            "disappointment",
            "garbage",
            "broken",
            "defective",
            "损坏",
            "缺件",
            "错发",
            "漏发",
        ]
    ):
        return Intent.COMPLAINT_DISPUTE
    if any(
        keyword in text
        for keyword in ["退款", "退货", "换货", "refund", "return", "exchange", "not what i was expecting"]
    ):
        return Intent.REFUND_RETURN
    if any(
        keyword in text
        for keyword in [
            "物流",
            "快递",
            "运单",
            "shipping",
            "shipment",
            "tracking",
            "delivery",
            "delivered",
            "where is my stuff",
            "no updates",
            "wrong apartment",
            "new address",
        ]
    ):
        return Intent.SHIPPING_STATUS
    if any(keyword in text for keyword in ["订单", "order", "cancel order", "ord-"]):
        return Intent.ORDER_STATUS
    if any(keyword in text for keyword in ["运费"]):
        return Intent.FAQ_POLICY
    return Intent.OTHER
