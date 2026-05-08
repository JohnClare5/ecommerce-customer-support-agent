"""SQLAlchemy models for MVP business data."""

from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base class for database models."""


class User(Base):
    """Customer user."""

    __tablename__ = "users"

    user_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_name: Mapped[str] = mapped_column(String(128))
    vip_level: Mapped[str] = mapped_column(String(32), default="standard")
    preferred_language: Mapped[str] = mapped_column(String(16), default="zh")
    risk_score: Mapped[float] = mapped_column(Float, default=0.0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    orders: Mapped[list["Order"]] = relationship(back_populates="user")
    tickets: Mapped[list["TicketRecord"]] = relationship(back_populates="user")


class Product(Base):
    """Sellable product."""

    __tablename__ = "products"

    product_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    category: Mapped[str] = mapped_column(String(64))
    title: Mapped[str] = mapped_column(String(255))
    sku: Mapped[str] = mapped_column(String(64))
    price: Mapped[float] = mapped_column(Float)
    stock: Mapped[int] = mapped_column(Integer, default=0)

    items: Mapped[list["OrderItem"]] = relationship(back_populates="product")


class Order(Base):
    """Customer order."""

    __tablename__ = "orders"

    order_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.user_id"))
    order_status: Mapped[str] = mapped_column(String(64))
    payment_status: Mapped[str] = mapped_column(String(64))
    total_amount: Mapped[float] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    shipped_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    delivered_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    user: Mapped[User] = relationship(back_populates="orders")
    items: Mapped[list["OrderItem"]] = relationship(back_populates="order")
    shipment: Mapped["Shipment | None"] = relationship(back_populates="order")
    refund: Mapped["Refund | None"] = relationship(back_populates="order")
    tickets: Mapped[list["TicketRecord"]] = relationship(back_populates="order")


class OrderItem(Base):
    """Line item in an order."""

    __tablename__ = "order_items"

    item_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    order_id: Mapped[str] = mapped_column(ForeignKey("orders.order_id"))
    product_id: Mapped[str] = mapped_column(ForeignKey("products.product_id"))
    quantity: Mapped[int] = mapped_column(Integer)
    price: Mapped[float] = mapped_column(Float)
    refund_eligible: Mapped[str] = mapped_column(String(8), default="yes")

    order: Mapped[Order] = relationship(back_populates="items")
    product: Mapped[Product] = relationship(back_populates="items")


class Shipment(Base):
    """Shipment tracking record."""

    __tablename__ = "shipments"

    shipment_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    order_id: Mapped[str] = mapped_column(ForeignKey("orders.order_id"), unique=True)
    logistics_no: Mapped[str] = mapped_column(String(64), unique=True)
    carrier: Mapped[str] = mapped_column(String(64))
    shipping_status: Mapped[str] = mapped_column(String(64))
    latest_tracking_event: Mapped[str] = mapped_column(Text)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    order: Mapped[Order] = relationship(back_populates="shipment")


class Refund(Base):
    """Refund or return record."""

    __tablename__ = "refunds"

    refund_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    order_id: Mapped[str] = mapped_column(ForeignKey("orders.order_id"), unique=True)
    refund_reason: Mapped[str] = mapped_column(String(255))
    refund_status: Mapped[str] = mapped_column(String(64))
    amount: Mapped[float] = mapped_column(Float)
    requested_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    approved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    order: Mapped[Order] = relationship(back_populates="refund")


class TicketRecord(Base):
    """Support ticket record."""

    __tablename__ = "tickets"

    ticket_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[str | None] = mapped_column(ForeignKey("users.user_id"), nullable=True)
    order_id: Mapped[str | None] = mapped_column(ForeignKey("orders.order_id"), nullable=True)
    issue_type: Mapped[str] = mapped_column(String(64))
    priority: Mapped[str] = mapped_column(String(32))
    ticket_status: Mapped[str] = mapped_column(String(64))
    summary: Mapped[str] = mapped_column(Text)
    assigned_team: Mapped[str] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user: Mapped[User | None] = relationship(back_populates="tickets")
    order: Mapped[Order | None] = relationship(back_populates="tickets")


class SupportSession(Base):
    """Persisted pending state for one support conversation."""

    __tablename__ = "support_sessions"

    session_id: Mapped[str] = mapped_column(String(128), primary_key=True)
    pending_intent: Mapped[str | None] = mapped_column(String(64), nullable=True)
    pending_slots_json: Mapped[str] = mapped_column(Text, default="{}")
    missing_slots_json: Mapped[str] = mapped_column(Text, default="[]")
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class ChatTrace(Base):
    """Persisted execution trace for one chat turn."""

    __tablename__ = "chat_traces"

    trace_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    session_id: Mapped[str] = mapped_column(String(128), index=True)
    user_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    message: Mapped[str] = mapped_column(Text)
    intent: Mapped[str] = mapped_column(String(64))
    tool_name: Mapped[str | None] = mapped_column(String(128), nullable=True)
    slots_json: Mapped[str] = mapped_column(Text, default="{}")
    missing_slots_json: Mapped[str] = mapped_column(Text, default="[]")
    requires_human: Mapped[str] = mapped_column(String(8), default="false")
    risk_level: Mapped[str] = mapped_column(String(32), default="low")
    risk_reasons_json: Mapped[str] = mapped_column(Text, default="[]")
    answer_preview: Mapped[str] = mapped_column(Text)
    citations_json: Mapped[str] = mapped_column(Text, default="[]")
    latency_ms: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
