from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from ecommerce_support_db.models import Base
from ecommerce_support_db.repository import TraceRepository
from ecommerce_support_shared.schemas import ChatResponse, Intent


def make_repo() -> TraceRepository:
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    session_factory = sessionmaker(bind=engine)
    return TraceRepository(session_factory())


def test_create_and_get_trace() -> None:
    repo = make_repo()
    response = ChatResponse(
        session_id="s1",
        intent=Intent.FAQ_POLICY,
        answer="answer",
        tool_name="search_policy_docs",
        debug={"tool_result": {"citations": [{"doc_id": "doc_1"}]}},
    )

    trace = repo.create_trace("refund policy", "u1", response, latency_ms=12)
    loaded = repo.get_trace(trace.trace_id)

    assert loaded is not None
    assert loaded.trace_id == trace.trace_id
    assert loaded.citations[0]["doc_id"] == "doc_1"


def test_list_traces_by_session() -> None:
    repo = make_repo()
    response = ChatResponse(session_id="s1", intent=Intent.OTHER, answer="answer")
    repo.create_trace("hello", None, response, latency_ms=1)

    traces = repo.list_traces(session_id="s1")

    assert len(traces) == 1
    assert traces[0].session_id == "s1"
