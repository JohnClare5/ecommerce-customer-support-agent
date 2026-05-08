"""Shared request, response, and tool schemas."""

from enum import StrEnum
from datetime import datetime

from pydantic import BaseModel, Field


class Intent(StrEnum):
    """Supported MVP intent labels."""

    FAQ_POLICY = "faq_policy"
    ORDER_STATUS = "order_status"
    SHIPPING_STATUS = "shipping_status"
    REFUND_RETURN = "refund_return"
    COMPLAINT_DISPUTE = "complaint_dispute"
    TICKET_FOLLOWUP = "ticket_followup"
    OTHER = "other"


class RiskLevel(StrEnum):
    """Risk levels used by the MVP risk router."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class ChatRequest(BaseModel):
    """Inbound chat request."""

    session_id: str = Field(default="default", min_length=1)
    user_id: str | None = None
    message: str = Field(min_length=1)


class ChatResponse(BaseModel):
    """Outbound chat response."""

    session_id: str
    intent: Intent
    answer: str
    requires_human: bool = False
    tool_name: str | None = None
    slots: dict[str, str] = Field(default_factory=dict)
    missing_slots: list[str] = Field(default_factory=list)
    debug: dict[str, object] = Field(default_factory=dict)
    trace_id: str | None = None
    risk_level: RiskLevel = RiskLevel.LOW
    risk_reasons: list[str] = Field(default_factory=list)


class SlotState(BaseModel):
    """Extracted and missing slots for one agent turn."""

    slots: dict[str, str] = Field(default_factory=dict)
    missing_slots: list[str] = Field(default_factory=list)


class SessionState(BaseModel):
    """Persisted session state for one pending multi-turn task."""

    session_id: str
    pending_intent: Intent | None = None
    pending_slots: dict[str, str] = Field(default_factory=dict)
    missing_slots: list[str] = Field(default_factory=list)


class DemoExample(BaseModel):
    """One example prompt shown in demo clients."""

    label: str
    message: str
    description: str


class TraceRecord(BaseModel):
    """One persisted chat execution trace."""

    trace_id: str
    session_id: str
    user_id: str | None = None
    message: str
    intent: Intent
    tool_name: str | None = None
    slots: dict[str, str] = Field(default_factory=dict)
    missing_slots: list[str] = Field(default_factory=list)
    requires_human: bool = False
    risk_level: RiskLevel = RiskLevel.LOW
    risk_reasons: list[str] = Field(default_factory=list)
    answer_preview: str
    citations: list[dict[str, object]] = Field(default_factory=list)
    latency_ms: int
    created_at: datetime


class ToolEvalCase(BaseModel):
    """One normalized tool routing evaluation case."""

    case_id: str
    query: str
    expected_tool: str
    expected_params: dict[str, object] = Field(default_factory=dict)
    expected_result_type: str
    intent: Intent | None = None
    risk_level: str | None = None
    notes: str | None = None


class ToolEvalResult(BaseModel):
    """Aggregate router and slot evaluation result."""

    total: int
    tool_correct: int
    param_correct: int
    tool_accuracy: float
    param_accuracy: float


class PolicyDocHit(BaseModel):
    """One retrieved FAQ / policy document hit."""

    doc_id: str
    title: str
    content: str
    category: str
    source: str
    score: float


class OrderStatus(BaseModel):
    """Structured order status result."""

    order_id: str
    status: str
    payment_status: str | None = None
    total_amount: float | None = None
    message: str


class ShippingStatus(BaseModel):
    """Structured shipping status result."""

    order_id: str | None = None
    logistics_no: str | None = None
    carrier: str | None = None
    shipping_status: str
    latest_tracking_event: str | None = None


class RefundStatus(BaseModel):
    """Structured refund status result."""

    order_id: str
    refund_status: str
    amount: float | None = None
    message: str


class TicketCreateRequest(BaseModel):
    """Structured ticket creation request."""

    user_id: str | None = None
    order_id: str | None = None
    issue_type: str
    priority: str = "medium"
    summary: str


class Ticket(BaseModel):
    """Structured ticket result."""

    ticket_id: str
    ticket_status: str
    assigned_team: str
    summary: str
    priority: str | None = None
    issue_type: str | None = None
    order_id: str | None = None


class TicketUpdateRequest(BaseModel):
    """Ticket update request."""

    ticket_status: str | None = None
    priority: str | None = None
    assigned_team: str | None = None
    summary: str | None = None


class TicketEscalateRequest(BaseModel):
    """Ticket escalation request."""

    reason: str = Field(min_length=1)
    priority: str = "high"
    assigned_team: str = "human_support"
