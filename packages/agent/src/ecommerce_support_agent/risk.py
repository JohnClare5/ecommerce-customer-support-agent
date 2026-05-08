"""Rule-based risk router for MVP escalation control."""

from __future__ import annotations

from ecommerce_support_shared.schemas import RiskLevel

HIGH_RISK_KEYWORDS = {
    "投诉": "complaint",
    "曝光": "public_exposure",
    "媒体": "media_threat",
    "律师": "legal_threat",
    "起诉": "legal_threat",
    "监管": "regulator_threat",
    "消协": "consumer_protection",
    "报警": "police_threat",
    "差评": "bad_review_threat",
    "unacceptable": "strong_dissatisfaction",
    "lawsuit": "legal_threat",
    "lawyer": "legal_threat",
    "media": "media_threat",
    "complaint": "complaint",
    "garbage": "strong_dissatisfaction",
}

MEDIUM_RISK_KEYWORDS = {
    "损坏": "damaged_item",
    "破损": "damaged_item",
    "缺件": "missing_item",
    "漏发": "missing_item",
    "错发": "wrong_item",
    "坏了": "quality_issue",
    "damaged": "damaged_item",
    "broken": "damaged_item",
    "missing": "missing_item",
    "wrong item": "wrong_item",
    "stopped working": "quality_issue",
}


def assess_risk(message: str) -> tuple[RiskLevel, list[str]]:
    """Assess risk level and reasons from the current user message."""

    text = message.lower()
    reasons: list[str] = []
    for keyword, reason in HIGH_RISK_KEYWORDS.items():
        if keyword.lower() in text and reason not in reasons:
            reasons.append(reason)
    if reasons:
        return RiskLevel.HIGH, reasons

    for keyword, reason in MEDIUM_RISK_KEYWORDS.items():
        if keyword.lower() in text and reason not in reasons:
            reasons.append(reason)
    if reasons:
        return RiskLevel.MEDIUM, reasons

    return RiskLevel.LOW, []
