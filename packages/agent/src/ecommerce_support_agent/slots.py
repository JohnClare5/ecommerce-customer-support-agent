"""Rule-based slot extraction and validation for the MVP harness."""

from __future__ import annotations

import re

from ecommerce_support_shared.schemas import Intent, SlotState

ORDER_ID_RE = re.compile(r"\b(?:ORD[-_]?\d+|ORDER[-_]?\d+)\b", re.IGNORECASE)
LOGISTICS_NO_RE = re.compile(
    r"\b(?:TRK[-_]?\d+|TRACK[-_]?\d+|SHIP[-_]?\d+|SF\d{8,}|YT\d{8,}|JD\d{8,})\b",
    re.IGNORECASE,
)


def normalize_identifier(value: str) -> str:
    """Normalize extracted identifiers into stable uppercase values."""

    return value.strip().upper()


def extract_slots(message: str) -> dict[str, str]:
    """Extract MVP business slots from a user message."""

    slots: dict[str, str] = {}
    order_match = ORDER_ID_RE.search(message)
    if order_match:
        slots["order_id"] = normalize_identifier(order_match.group(0))

    logistics_match = LOGISTICS_NO_RE.search(message)
    if logistics_match:
        slots["logistics_no"] = normalize_identifier(logistics_match.group(0))

    return slots


def required_slots_for_intent(intent: Intent, slots: dict[str, str] | None = None) -> list[str]:
    """Return required slots for an intent after considering available alternatives."""

    available = slots or {}
    if intent in {Intent.ORDER_STATUS, Intent.REFUND_RETURN} and not available.get("order_id"):
        return ["order_id"]
    if intent == Intent.SHIPPING_STATUS and not (
        available.get("order_id") or available.get("logistics_no")
    ):
        return ["order_id_or_logistics_no"]
    return []


def validate_slots(intent: Intent, slots: dict[str, str]) -> SlotState:
    """Validate extracted slots for the routed intent."""

    return SlotState(slots=slots, missing_slots=required_slots_for_intent(intent, slots))
