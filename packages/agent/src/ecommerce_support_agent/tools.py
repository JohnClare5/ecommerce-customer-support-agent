"""Typed MVP tools."""

from ecommerce_support_agent.retrieval import search_policy_documents
from ecommerce_support_db.repository import BusinessRepository, TicketRepository
from ecommerce_support_db.session import SessionLocal
from ecommerce_support_shared.schemas import OrderStatus, PolicyDocHit, RefundStatus, ShippingStatus, Ticket


def search_policy_docs(query: str, top_k: int = 3) -> tuple[str, list[PolicyDocHit]]:
    """Search local FAQ / policy documents and return a grounded answer."""

    hits = search_policy_documents(query=query, top_k=top_k)
    if not hits:
        return "暂未检索到相关政策或 FAQ，请补充更具体的问题。", []

    best = hits[0]
    answer_lines = [
        f"根据知识库中「{best.title}」的内容：",
        _extract_answer_text(best.content),
        "",
        "参考来源：",
    ]
    answer_lines.extend(
        f"- {hit.doc_id}｜{hit.title}｜{hit.source}｜score={hit.score:.3f}" for hit in hits
    )
    return "\n".join(answer_lines), hits


def _extract_answer_text(content: str) -> str:
    """Extract a concise answer segment from normalized FAQ content."""

    marker = "\nA:"
    if marker in content:
        return content.split(marker, maxsplit=1)[1].strip()
    return content.strip()[:800]


def get_order_status(order_id: str | None = None) -> OrderStatus:
    """Return order status from the business database."""

    resolved_order_id = order_id or "UNKNOWN"
    with SessionLocal() as session:
        return BusinessRepository(session).get_order_status(resolved_order_id)


def get_shipping_status(
    order_id: str | None = None,
    logistics_no: str | None = None,
) -> ShippingStatus:
    """Return shipping status from the business database."""

    with SessionLocal() as session:
        return BusinessRepository(session).get_shipping_status(order_id=order_id, logistics_no=logistics_no)


def get_refund_status(order_id: str | None = None) -> RefundStatus:
    """Return refund status from the business database."""

    resolved_order_id = order_id or "UNKNOWN"
    with SessionLocal() as session:
        return BusinessRepository(session).get_refund_status(resolved_order_id)


def create_support_ticket(
    user_id: str | None,
    order_id: str | None,
    summary: str,
    priority: str = "medium",
    issue_type: str = "after_sales",
) -> Ticket:
    """Create a support ticket in the business database."""

    with SessionLocal() as session:
        return TicketRepository(session).create_support_ticket(
            user_id=user_id,
            order_id=order_id,
            summary=summary,
            priority=priority,
            issue_type=issue_type,
        )
