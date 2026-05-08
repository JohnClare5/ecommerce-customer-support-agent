"""LangGraph-compatible MVP workflow."""

from typing import Any

from langgraph.graph import END, StateGraph

from ecommerce_support_agent.risk import assess_risk
from ecommerce_support_agent.router import is_slot_only_message, route_intent
from ecommerce_support_agent.session_state import (
    clear_session_state,
    get_session_state,
    save_session_state,
)
from ecommerce_support_agent.slots import extract_slots, validate_slots
from ecommerce_support_agent.state import AgentState
from ecommerce_support_agent.tools import (
    create_support_ticket,
    get_order_status,
    get_refund_status,
    get_shipping_status,
    search_policy_docs,
)
from ecommerce_support_shared.schemas import ChatResponse, Intent, RiskLevel


def router_node(state: AgentState) -> AgentState:
    """Classify intent, assess risk, and inherit pending intent when applicable."""

    session_state = get_session_state(state["session_id"])
    extracted_slots = extract_slots(state["message"])
    routed_intent = route_intent(state["message"])
    risk_level, risk_reasons = assess_risk(state["message"])

    if risk_level in {RiskLevel.HIGH, RiskLevel.MEDIUM}:
        routed_intent = Intent.COMPLAINT_DISPUTE

    if session_state and extracted_slots and (
        routed_intent == Intent.OTHER or is_slot_only_message(state["message"])
    ):
        intent = session_state.pending_intent or routed_intent
        slots = {**session_state.pending_slots, **extracted_slots}
        return {
            **state,
            "intent": intent,
            "slots": slots,
            "risk_level": risk_level,
            "risk_reasons": risk_reasons,
            "session_pending_intent": session_state.pending_intent.value
            if session_state.pending_intent
            else None,
        }

    return {
        **state,
        "intent": routed_intent,
        "slots": extracted_slots,
        "risk_level": risk_level,
        "risk_reasons": risk_reasons,
    }


def slot_extraction_node(state: AgentState) -> AgentState:
    """Keep extracted slots from router state."""

    return state


def slot_validation_node(state: AgentState) -> AgentState:
    """Validate required slots for the routed intent."""

    slot_state = validate_slots(state["intent"], state.get("slots", {}))
    return {**state, "slots": slot_state.slots, "missing_slots": slot_state.missing_slots}


def faq_node(state: AgentState) -> AgentState:
    """Handle FAQ and policy questions."""

    clear_session_state(state["session_id"])
    answer, hits = search_policy_docs(state["message"])
    return {
        **state,
        "answer": answer,
        "tool_name": "search_policy_docs",
        "tool_result": {"citations": [hit.model_dump() for hit in hits]},
        "requires_human": False,
    }


def order_node(state: AgentState) -> AgentState:
    """Handle order status questions."""

    clear_session_state(state["session_id"])
    result = get_order_status(order_id=state.get("slots", {}).get("order_id"))
    return {
        **state,
        "answer": result.message,
        "tool_name": "get_order_status",
        "tool_result": result.model_dump(),
        "requires_human": False,
    }


def shipping_node(state: AgentState) -> AgentState:
    """Handle shipping status questions."""

    clear_session_state(state["session_id"])
    slots = state.get("slots", {})
    result = get_shipping_status(order_id=slots.get("order_id"), logistics_no=slots.get("logistics_no"))
    return {
        **state,
        "answer": result.latest_tracking_event or "物流查询暂无结果。",
        "tool_name": "get_shipping_status",
        "tool_result": result.model_dump(),
        "requires_human": False,
    }


def refund_node(state: AgentState) -> AgentState:
    """Handle refund and return questions."""

    clear_session_state(state["session_id"])
    result = get_refund_status(order_id=state.get("slots", {}).get("order_id"))
    return {
        **state,
        "answer": result.message,
        "tool_name": "get_refund_status",
        "tool_result": result.model_dump(),
        "requires_human": False,
    }


def escalation_node(state: AgentState) -> AgentState:
    """Create a support ticket for complaint or escalation cases."""

    clear_session_state(state["session_id"])
    risk_level = state.get("risk_level", RiskLevel.LOW)
    risk_reasons = state.get("risk_reasons", [])
    priority = "high" if risk_level == RiskLevel.HIGH else "medium"
    summary = state["message"]
    if risk_reasons:
        summary = f"{summary}\n风险原因：{', '.join(risk_reasons)}"
    ticket = create_support_ticket(
        user_id=state.get("user_id"),
        order_id=state.get("slots", {}).get("order_id"),
        summary=summary,
        priority=priority,
        issue_type="risk_escalation" if risk_level == RiskLevel.HIGH else "after_sales",
    )
    answer = (
        f"已为你创建售后工单 {ticket.ticket_id}，当前状态：{ticket.ticket_status}，"
        f"优先级：{ticket.priority or priority}。"
    )
    return {
        **state,
        "answer": answer,
        "tool_name": "create_support_ticket",
        "tool_result": ticket.model_dump(),
        "requires_human": True,
    }


def follow_up_node(state: AgentState) -> AgentState:
    """Ask for missing required business slots and persist pending state."""

    missing_slots = state.get("missing_slots", [])
    save_session_state(
        session_id=state["session_id"],
        pending_intent=state["intent"],
        pending_slots=state.get("slots", {}),
        missing_slots=missing_slots,
    )
    if "order_id_or_logistics_no" in missing_slots:
        answer = "请提供订单号或物流单号，我再帮你查询物流状态。"
    elif "order_id" in missing_slots:
        answer = "请提供订单号，我再帮你查询对应的订单或售后状态。"
    else:
        answer = "请补充必要信息后，我再继续处理。"
    return {
        **state,
        "answer": answer,
        "tool_name": None,
        "tool_result": None,
        "requires_human": False,
    }


def fallback_node(state: AgentState) -> AgentState:
    """Handle unsupported or unclear messages."""

    clear_session_state(state["session_id"])
    return {
        **state,
        "answer": "我可以帮助查询订单、物流、退款政策，或创建售后工单。请补充你的问题或订单信息。",
        "tool_name": None,
        "tool_result": None,
        "requires_human": False,
    }


def select_after_validation(state: AgentState) -> str:
    """Route to follow-up when required slots are missing."""

    if state.get("missing_slots"):
        return "follow_up"
    return select_next_node(state)


def select_next_node(state: AgentState) -> str:
    """Map the routed intent to the next workflow node."""

    intent = state["intent"]
    if intent == Intent.FAQ_POLICY:
        return "faq"
    if intent == Intent.ORDER_STATUS:
        return "order"
    if intent == Intent.SHIPPING_STATUS:
        return "shipping"
    if intent == Intent.REFUND_RETURN:
        return "refund"
    if intent in {Intent.COMPLAINT_DISPUTE, Intent.TICKET_FOLLOWUP}:
        return "escalation"
    return "fallback"


def build_graph():
    """Build and compile the MVP agent workflow graph."""

    graph = StateGraph(AgentState)
    graph.add_node("router", router_node)
    graph.add_node("slot_extraction", slot_extraction_node)
    graph.add_node("slot_validation", slot_validation_node)
    graph.add_node("faq", faq_node)
    graph.add_node("order", order_node)
    graph.add_node("shipping", shipping_node)
    graph.add_node("refund", refund_node)
    graph.add_node("escalation", escalation_node)
    graph.add_node("follow_up", follow_up_node)
    graph.add_node("fallback", fallback_node)
    graph.set_entry_point("router")
    graph.add_edge("router", "slot_extraction")
    graph.add_edge("slot_extraction", "slot_validation")
    graph.add_conditional_edges(
        "slot_validation",
        select_after_validation,
        {
            "faq": "faq",
            "order": "order",
            "shipping": "shipping",
            "refund": "refund",
            "escalation": "escalation",
            "follow_up": "follow_up",
            "fallback": "fallback",
        },
    )
    for node_name in ["faq", "order", "shipping", "refund", "escalation", "follow_up", "fallback"]:
        graph.add_edge(node_name, END)
    return graph.compile()


def build_debug(result: dict[str, Any]) -> dict[str, object]:
    """Build lightweight debug information for MVP inspection."""

    return {
        "tool_result": result.get("tool_result"),
        "requires_follow_up": bool(result.get("missing_slots")),
        "session_pending_intent": result.get("session_pending_intent"),
        "risk": {
            "level": result.get("risk_level", RiskLevel.LOW),
            "reasons": result.get("risk_reasons", []),
        },
    }


def run_agent(session_id: str, message: str, user_id: str | None = None) -> ChatResponse:
    """Run the MVP workflow and return a typed chat response."""

    graph = build_graph()
    result = graph.invoke({"session_id": session_id, "user_id": user_id, "message": message})
    return ChatResponse(
        session_id=session_id,
        intent=result["intent"],
        answer=result["answer"],
        requires_human=result.get("requires_human", False),
        tool_name=result.get("tool_name"),
        slots=result.get("slots", {}),
        missing_slots=result.get("missing_slots", []),
        debug=build_debug(result),
        risk_level=result.get("risk_level", RiskLevel.LOW),
        risk_reasons=result.get("risk_reasons", []),
    )
