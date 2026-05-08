"""Session state helpers for multi-turn slot carryover."""

from __future__ import annotations

from ecommerce_support_db.repository import SessionRepository
from ecommerce_support_db.session import SessionLocal
from ecommerce_support_shared.schemas import Intent, SessionState


def get_session_state(session_id: str) -> SessionState | None:
    """Load pending state for a session."""

    with SessionLocal() as session:
        return SessionRepository(session).get_session_state(session_id)


def save_session_state(
    session_id: str,
    pending_intent: Intent,
    pending_slots: dict[str, str],
    missing_slots: list[str],
) -> None:
    """Persist pending state for a session."""

    with SessionLocal() as session:
        SessionRepository(session).save_session_state(
            session_id=session_id,
            pending_intent=pending_intent,
            pending_slots=pending_slots,
            missing_slots=missing_slots,
        )


def clear_session_state(session_id: str) -> None:
    """Clear pending state for a session."""

    with SessionLocal() as session:
        SessionRepository(session).clear_session_state(session_id)
