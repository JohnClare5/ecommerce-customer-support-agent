from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from ecommerce_support_db.models import Base
from ecommerce_support_db.repository import SessionRepository
from ecommerce_support_shared.schemas import Intent


def make_repo() -> SessionRepository:
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    session_factory = sessionmaker(bind=engine)
    return SessionRepository(session_factory())


def test_save_and_load_session_state() -> None:
    repo = make_repo()

    repo.save_session_state(
        session_id="s1",
        pending_intent=Intent.REFUND_RETURN,
        pending_slots={"order_id": "ORD-1"},
        missing_slots=[],
    )
    state = repo.get_session_state("s1")

    assert state is not None
    assert state.pending_intent == Intent.REFUND_RETURN
    assert state.pending_slots == {"order_id": "ORD-1"}


def test_clear_session_state() -> None:
    repo = make_repo()
    repo.save_session_state("s1", Intent.SHIPPING_STATUS, {}, ["order_id_or_logistics_no"])

    repo.clear_session_state("s1")

    assert repo.get_session_state("s1") is None
