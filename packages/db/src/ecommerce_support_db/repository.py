"""Repository layer for MVP business, session, ticket, and trace tools."""

from __future__ import annotations

import json
from datetime import datetime
from uuid import uuid4

from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from ecommerce_support_db.models import ChatTrace, Order, Refund, Shipment, SupportSession, TicketRecord
from ecommerce_support_shared.schemas import (
    ChatResponse,
    Intent,
    OrderStatus,
    RefundStatus,
    RiskLevel,
    SessionState,
    ShippingStatus,
    Ticket,
    TicketUpdateRequest,
    TraceRecord,
)


def ticket_to_schema(ticket: TicketRecord) -> Ticket:
    """Convert a ticket ORM record to public schema."""

    return Ticket(
        ticket_id=ticket.ticket_id,
        ticket_status=ticket.ticket_status,
        assigned_team=ticket.assigned_team,
        summary=ticket.summary,
        priority=ticket.priority,
        issue_type=ticket.issue_type,
        order_id=ticket.order_id,
    )


class BusinessRepository:
    """Database-backed business operations used by agent tools."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def get_order_status(self, order_id: str) -> OrderStatus:
        """Return order status for an order id."""

        order = self.session.get(Order, order_id)
        if order is None:
            return OrderStatus(
                order_id=order_id,
                status="not_found",
                payment_status=None,
                total_amount=None,
                message=f"未找到订单 {order_id}，请确认订单号是否正确。",
            )
        return OrderStatus(
            order_id=order.order_id,
            status=order.order_status,
            payment_status=order.payment_status,
            total_amount=order.total_amount,
            message=(
                f"订单 {order.order_id} 当前状态为 {order.order_status}，"
                f"支付状态为 {order.payment_status}，订单金额 {order.total_amount:.2f} 元。"
            ),
        )

    def get_shipping_status(
        self,
        order_id: str | None = None,
        logistics_no: str | None = None,
    ) -> ShippingStatus:
        """Return shipping status by order id or logistics number."""

        statement = select(Shipment)
        if logistics_no:
            statement = statement.where(Shipment.logistics_no == logistics_no)
        elif order_id:
            statement = statement.where(Shipment.order_id == order_id)
        else:
            return ShippingStatus(
                order_id=None,
                logistics_no=None,
                shipping_status="missing_params",
                latest_tracking_event="请提供订单号或物流单号。",
            )

        shipment = self.session.scalars(statement).first()
        if shipment is None:
            return ShippingStatus(
                order_id=order_id,
                logistics_no=logistics_no,
                shipping_status="not_found",
                latest_tracking_event="未找到对应物流记录，请确认订单号或物流单号是否正确。",
            )
        return ShippingStatus(
            order_id=shipment.order_id,
            logistics_no=shipment.logistics_no,
            carrier=shipment.carrier,
            shipping_status=shipment.shipping_status,
            latest_tracking_event=(
                f"{shipment.carrier} {shipment.logistics_no} 当前状态为 "
                f"{shipment.shipping_status}。最新轨迹：{shipment.latest_tracking_event}"
            ),
        )

    def get_refund_status(self, order_id: str) -> RefundStatus:
        """Return refund status for an order id."""

        refund = self.session.scalars(select(Refund).where(Refund.order_id == order_id)).first()
        if refund is None:
            return RefundStatus(
                order_id=order_id,
                refund_status="not_found",
                amount=None,
                message=f"订单 {order_id} 暂无退款记录。如需申请售后，可以继续描述问题。",
            )
        return RefundStatus(
            order_id=refund.order_id,
            refund_status=refund.refund_status,
            amount=refund.amount,
            message=(
                f"订单 {refund.order_id} 的退款状态为 {refund.refund_status}，"
                f"退款金额 {refund.amount:.2f} 元，原因：{refund.refund_reason}。"
            ),
        )

    def create_support_ticket(
        self,
        user_id: str | None,
        order_id: str | None,
        summary: str,
        priority: str = "medium",
        issue_type: str = "after_sales",
    ) -> Ticket:
        """Backward-compatible ticket creation helper."""

        return TicketRepository(self.session).create_support_ticket(
            user_id=user_id,
            order_id=order_id,
            summary=summary,
            priority=priority,
            issue_type=issue_type,
        )


class TicketRepository:
    """Support ticket operations."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def create_support_ticket(
        self,
        user_id: str | None,
        order_id: str | None,
        summary: str,
        priority: str = "medium",
        issue_type: str = "after_sales",
    ) -> Ticket:
        """Create a support ticket and return its public representation."""

        ticket = TicketRecord(
            ticket_id=f"TICKET-{uuid4().hex[:8].upper()}",
            user_id=user_id,
            order_id=order_id,
            issue_type=issue_type,
            priority=priority,
            ticket_status="created",
            summary=summary,
            assigned_team="after_sales" if priority != "high" else "human_support",
        )
        self.session.add(ticket)
        self.session.commit()
        self.session.refresh(ticket)
        return ticket_to_schema(ticket)

    def get_ticket(self, ticket_id: str) -> Ticket | None:
        """Return one ticket."""

        ticket = self.session.get(TicketRecord, ticket_id)
        return ticket_to_schema(ticket) if ticket else None

    def list_tickets(self, order_id: str | None = None, limit: int = 50) -> list[Ticket]:
        """List recent tickets."""

        statement = select(TicketRecord).order_by(desc(TicketRecord.created_at)).limit(limit)
        if order_id:
            statement = (
                select(TicketRecord)
                .where(TicketRecord.order_id == order_id)
                .order_by(desc(TicketRecord.created_at))
                .limit(limit)
            )
        return [ticket_to_schema(ticket) for ticket in self.session.scalars(statement).all()]

    def update_ticket(self, ticket_id: str, request: TicketUpdateRequest) -> Ticket | None:
        """Update ticket fields."""

        ticket = self.session.get(TicketRecord, ticket_id)
        if ticket is None:
            return None
        for field in ["ticket_status", "priority", "assigned_team", "summary"]:
            value = getattr(request, field)
            if value is not None:
                setattr(ticket, field, value)
        ticket.updated_at = datetime.utcnow()
        self.session.commit()
        self.session.refresh(ticket)
        return ticket_to_schema(ticket)

    def escalate_ticket(
        self,
        ticket_id: str,
        reason: str,
        priority: str = "high",
        assigned_team: str = "human_support",
    ) -> Ticket | None:
        """Escalate a ticket to human support."""

        ticket = self.session.get(TicketRecord, ticket_id)
        if ticket is None:
            return None
        ticket.priority = priority
        ticket.assigned_team = assigned_team
        ticket.ticket_status = "escalated"
        ticket.summary = f"{ticket.summary}\n升级原因：{reason}"
        ticket.updated_at = datetime.utcnow()
        self.session.commit()
        self.session.refresh(ticket)
        return ticket_to_schema(ticket)


class SessionRepository:
    """Persistence for one pending multi-turn support task per session."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def get_session_state(self, session_id: str) -> SessionState | None:
        """Return pending session state if present."""

        record = self.session.get(SupportSession, session_id)
        if record is None or record.pending_intent is None:
            return None
        return SessionState(
            session_id=record.session_id,
            pending_intent=Intent(record.pending_intent),
            pending_slots=json.loads(record.pending_slots_json or "{}"),
            missing_slots=json.loads(record.missing_slots_json or "[]"),
        )

    def save_session_state(
        self,
        session_id: str,
        pending_intent: Intent,
        pending_slots: dict[str, str],
        missing_slots: list[str],
    ) -> None:
        """Upsert pending session state."""

        record = self.session.get(SupportSession, session_id)
        if record is None:
            record = SupportSession(session_id=session_id)
            self.session.add(record)
        record.pending_intent = pending_intent.value
        record.pending_slots_json = json.dumps(pending_slots, ensure_ascii=False)
        record.missing_slots_json = json.dumps(missing_slots, ensure_ascii=False)
        record.updated_at = datetime.utcnow()
        self.session.commit()

    def clear_session_state(self, session_id: str) -> None:
        """Clear pending state for a session."""

        record = self.session.get(SupportSession, session_id)
        if record is None:
            return
        record.pending_intent = None
        record.pending_slots_json = "{}"
        record.missing_slots_json = "[]"
        record.updated_at = datetime.utcnow()
        self.session.commit()


class TraceRepository:
    """Persistence and queries for chat execution traces."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def create_trace(
        self,
        request_message: str,
        user_id: str | None,
        response: ChatResponse,
        latency_ms: int,
    ) -> TraceRecord:
        """Persist one chat response trace."""

        citations = ((response.debug.get("tool_result") or {}).get("citations") or [])
        trace = ChatTrace(
            trace_id=f"TRACE-{uuid4().hex[:10].upper()}",
            session_id=response.session_id,
            user_id=user_id,
            message=request_message,
            intent=response.intent.value,
            tool_name=response.tool_name,
            slots_json=json.dumps(response.slots, ensure_ascii=False),
            missing_slots_json=json.dumps(response.missing_slots, ensure_ascii=False),
            requires_human="true" if response.requires_human else "false",
            risk_level=response.risk_level.value,
            risk_reasons_json=json.dumps(response.risk_reasons, ensure_ascii=False),
            answer_preview=response.answer[:500],
            citations_json=json.dumps(citations, ensure_ascii=False),
            latency_ms=latency_ms,
        )
        self.session.add(trace)
        self.session.commit()
        self.session.refresh(trace)
        return self._to_schema(trace)

    def list_traces(self, session_id: str | None = None, limit: int = 50) -> list[TraceRecord]:
        """List recent traces, optionally scoped to a session."""

        statement = select(ChatTrace).order_by(desc(ChatTrace.created_at)).limit(limit)
        if session_id:
            statement = (
                select(ChatTrace)
                .where(ChatTrace.session_id == session_id)
                .order_by(desc(ChatTrace.created_at))
                .limit(limit)
            )
        return [self._to_schema(trace) for trace in self.session.scalars(statement).all()]

    def get_trace(self, trace_id: str) -> TraceRecord | None:
        """Return one trace by id."""

        trace = self.session.get(ChatTrace, trace_id)
        return self._to_schema(trace) if trace else None

    @staticmethod
    def _to_schema(trace: ChatTrace) -> TraceRecord:
        """Convert ORM trace to Pydantic schema."""

        return TraceRecord(
            trace_id=trace.trace_id,
            session_id=trace.session_id,
            user_id=trace.user_id,
            message=trace.message,
            intent=Intent(trace.intent),
            tool_name=trace.tool_name,
            slots=json.loads(trace.slots_json or "{}"),
            missing_slots=json.loads(trace.missing_slots_json or "[]"),
            requires_human=trace.requires_human == "true",
            risk_level=RiskLevel(trace.risk_level),
            risk_reasons=json.loads(trace.risk_reasons_json or "[]"),
            answer_preview=trace.answer_preview,
            citations=json.loads(trace.citations_json or "[]"),
            latency_ms=trace.latency_ms,
            created_at=trace.created_at,
        )
