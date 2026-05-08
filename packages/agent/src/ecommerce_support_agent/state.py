"""Agent state definitions."""

from typing import TypedDict

from ecommerce_support_shared.schemas import Intent


class AgentState(TypedDict, total=False):
    """Minimal state carried through the MVP workflow."""

    session_id: str
    user_id: str | None
    message: str
    intent: Intent
    slots: dict[str, str]
    missing_slots: list[str]
    answer: str
    requires_human: bool
    tool_name: str | None
    tool_result: dict[str, object] | None
    debug: dict[str, object]
    session_pending_intent: str | None
    risk_level: str
    risk_reasons: list[str]
