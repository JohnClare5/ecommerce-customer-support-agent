"""FastAPI entrypoint."""

from time import perf_counter

from fastapi import FastAPI, HTTPException, Query

from ecommerce_support_agent import run_agent
from ecommerce_support_db.repository import SessionRepository, TicketRepository, TraceRepository
from ecommerce_support_db.session import SessionLocal
from ecommerce_support_shared.config import get_settings
from ecommerce_support_shared.schemas import (
    ChatRequest,
    ChatResponse,
    DemoExample,
    SessionState,
    Ticket,
    TicketEscalateRequest,
    TicketUpdateRequest,
    TraceRecord,
)

settings = get_settings()

app = FastAPI(title=settings.app_name)

DEMO_EXAMPLES = [
    DemoExample(label="订单查询", message="我的订单 ORD-10001 现在什么状态？", description="DB-backed order status lookup"),
    DemoExample(label="物流查询", message="帮我查一下物流 SF10000001", description="DB-backed shipping status lookup"),
    DemoExample(label="退款查询", message="订单 ORD-10002 退款进度怎么样？", description="DB-backed refund status lookup"),
    DemoExample(label="售后升级", message="订单 ORD-10003 商品损坏，我要投诉", description="Create a support ticket"),
    DemoExample(label="高风险投诉", message="订单 ORD-10003 商品坏了，我要投诉到媒体曝光", description="High-risk escalation"),
    DemoExample(label="退款追问", message="帮我查一下退款", description="Ask for missing order id and persist pending state"),
    DemoExample(label="政策问答", message="refund policy", description="FAQ retrieval with citations"),
]


@app.get("/health")
def health() -> dict[str, str]:
    """Return service health status."""

    return {"status": "ok", "service": settings.app_name}


@app.get("/demo/examples", response_model=list[DemoExample])
def demo_examples() -> list[DemoExample]:
    """Return curated demo prompts."""

    return DEMO_EXAMPLES


@app.get("/sessions/{session_id}", response_model=SessionState | None)
def get_session(session_id: str) -> SessionState | None:
    """Return pending state for a session."""

    with SessionLocal() as session:
        return SessionRepository(session).get_session_state(session_id)


@app.delete("/sessions/{session_id}")
def clear_session(session_id: str) -> dict[str, str]:
    """Clear pending state for a session."""

    with SessionLocal() as session:
        SessionRepository(session).clear_session_state(session_id)
    return {"status": "cleared", "session_id": session_id}


@app.get("/tickets", response_model=list[Ticket])
def list_tickets(
    order_id: str | None = None,
    limit: int = Query(default=50, ge=1, le=200),
) -> list[Ticket]:
    """List recent support tickets."""

    with SessionLocal() as session:
        return TicketRepository(session).list_tickets(order_id=order_id, limit=limit)


@app.get("/tickets/{ticket_id}", response_model=Ticket)
def get_ticket(ticket_id: str) -> Ticket:
    """Return one support ticket."""

    with SessionLocal() as session:
        ticket = TicketRepository(session).get_ticket(ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


@app.patch("/tickets/{ticket_id}", response_model=Ticket)
def update_ticket(ticket_id: str, request: TicketUpdateRequest) -> Ticket:
    """Update ticket fields."""

    with SessionLocal() as session:
        ticket = TicketRepository(session).update_ticket(ticket_id, request)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


@app.post("/tickets/{ticket_id}/escalate", response_model=Ticket)
def escalate_ticket(ticket_id: str, request: TicketEscalateRequest) -> Ticket:
    """Escalate a ticket to human support."""

    with SessionLocal() as session:
        ticket = TicketRepository(session).escalate_ticket(
            ticket_id=ticket_id,
            reason=request.reason,
            priority=request.priority,
            assigned_team=request.assigned_team,
        )
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


@app.get("/traces", response_model=list[TraceRecord])
def list_traces(
    session_id: str | None = None,
    limit: int = Query(default=50, ge=1, le=200),
) -> list[TraceRecord]:
    """List recent chat execution traces."""

    with SessionLocal() as session:
        return TraceRepository(session).list_traces(session_id=session_id, limit=limit)


@app.get("/traces/{trace_id}", response_model=TraceRecord)
def get_trace(trace_id: str) -> TraceRecord:
    """Return one trace by id."""

    with SessionLocal() as session:
        trace = TraceRepository(session).get_trace(trace_id)
    if trace is None:
        raise HTTPException(status_code=404, detail="Trace not found")
    return trace


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    """Run one MVP agent turn and persist a trace."""

    started_at = perf_counter()
    response = run_agent(
        session_id=request.session_id,
        user_id=request.user_id,
        message=request.message,
    )
    latency_ms = int((perf_counter() - started_at) * 1000)
    with SessionLocal() as session:
        trace = TraceRepository(session).create_trace(
            request_message=request.message,
            user_id=request.user_id,
            response=response,
            latency_ms=latency_ms,
        )
    response.trace_id = trace.trace_id
    response.debug["trace"] = {"trace_id": trace.trace_id, "latency_ms": latency_ms}
    return response
