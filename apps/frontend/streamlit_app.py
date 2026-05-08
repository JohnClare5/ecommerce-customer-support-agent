"""Streamlit demo frontend."""

from __future__ import annotations

import uuid
from typing import Any

import requests
import streamlit as st

st.set_page_config(page_title="电商客服与售后协同智能体系统", layout="wide")

DEFAULT_API_BASE_URL = "http://localhost:8000"


def api_base_url() -> str:
    """Return normalized API base URL."""

    return st.session_state.get("api_base_url", DEFAULT_API_BASE_URL).rstrip("/")


def fetch_examples() -> list[dict[str, str]]:
    """Fetch demo examples from the backend."""

    try:
        response = requests.get(f"{api_base_url()}/demo/examples", timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.RequestException:
        return [
            {"label": "订单查询", "message": "我的订单 ORD-10001 现在什么状态？", "description": "DB-backed order lookup"},
            {"label": "物流查询", "message": "帮我查一下物流 SF10000001", "description": "DB-backed shipping lookup"},
            {"label": "退款查询", "message": "订单 ORD-10002 退款进度怎么样？", "description": "DB-backed refund lookup"},
            {"label": "退款追问", "message": "帮我查一下退款", "description": "Multi-turn missing slot demo"},
            {"label": "政策问答", "message": "refund policy", "description": "FAQ retrieval with citations"},
        ]


def post_chat(message: str, session_id: str, user_id: str | None) -> dict[str, Any]:
    """Call the chat API."""

    response = requests.post(
        f"{api_base_url()}/chat",
        json={"session_id": session_id, "user_id": user_id, "message": message},
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


def get_session_state(session_id: str) -> dict[str, Any] | None:
    """Fetch pending session state."""

    try:
        response = requests.get(f"{api_base_url()}/sessions/{session_id}", timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.RequestException:
        return None


def clear_session_state(session_id: str) -> None:
    """Clear pending session state."""

    requests.delete(f"{api_base_url()}/sessions/{session_id}", timeout=10)


def ensure_state() -> None:
    """Initialize Streamlit session state."""

    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "session_id" not in st.session_state:
        st.session_state.session_id = f"demo-{uuid.uuid4().hex[:8]}"
    if "api_base_url" not in st.session_state:
        st.session_state.api_base_url = DEFAULT_API_BASE_URL
    if "pending_prompt" not in st.session_state:
        st.session_state.pending_prompt = ""


def render_assistant_payload(payload: dict[str, Any]) -> None:
    """Render assistant answer plus operational metadata."""

    st.markdown(payload["answer"])
    meta_cols = st.columns(4)
    meta_cols[0].metric("Intent", payload["intent"])
    meta_cols[1].metric("Tool", payload.get("tool_name") or "follow-up")
    meta_cols[2].metric("Missing", ", ".join(payload.get("missing_slots") or []) or "none")
    meta_cols[3].metric("Human", "yes" if payload.get("requires_human") else "no")
    st.caption(
        f"Risk: {payload.get('risk_level', 'low')} "
        f"{', '.join(payload.get('risk_reasons') or [])}"
    )
    if payload.get("trace_id"):
        st.caption(f"Trace: {payload['trace_id']}")

    with st.expander("Debug payload", expanded=False):
        st.json(
            {
                "slots": payload.get("slots", {}),
                "missing_slots": payload.get("missing_slots", []),
                "debug": payload.get("debug", {}),
            }
        )

    citations = ((payload.get("debug") or {}).get("tool_result") or {}).get("citations") or []
    if citations:
        st.caption("Citations")
        for citation in citations[:3]:
            st.write(
                f"{citation['doc_id']} | {citation['title']} | "
                f"{citation['source']} | score={citation['score']:.3f}"
            )


ensure_state()

st.markdown(
    """
    <style>
    .stApp {
        background:
            linear-gradient(135deg, rgba(246, 248, 244, 0.98), rgba(235, 241, 242, 0.98)),
            repeating-linear-gradient(90deg, rgba(30, 41, 59, 0.04) 0 1px, transparent 1px 92px);
    }
    [data-testid="stSidebar"] {
        background: #eef3ef;
        border-right: 1px solid #d8e1da;
    }
    .block-container {
        padding-top: 1.8rem;
        max-width: 1280px;
    }
    div[data-testid="stMetric"] {
        background: rgba(255,255,255,0.68);
        border: 1px solid #d7ded8;
        border-radius: 8px;
        padding: 0.75rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.text_input("API Base URL", key="api_base_url")
    st.text_input("Session ID", key="session_id")
    user_id = st.text_input("User ID", value="USER-10003")

    col_a, col_b = st.columns(2)
    if col_a.button("New Session", use_container_width=True):
        st.session_state.session_id = f"demo-{uuid.uuid4().hex[:8]}"
        st.session_state.messages = []
        st.rerun()
    if col_b.button("Clear State", use_container_width=True):
        clear_session_state(st.session_state.session_id)
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.caption("Pending State")
    pending_state = get_session_state(st.session_state.session_id)
    st.json(pending_state or {"status": "none"})

st.title("电商客服与售后协同智能体系统")
st.caption("E-commerce Customer Support Agent")

left, right = st.columns([0.68, 0.32], gap="large")

with right:
    st.subheader("Demo Prompts")
    for example in fetch_examples():
        if st.button(example["label"], help=example["description"], use_container_width=True):
            st.session_state.pending_prompt = example["message"]
            st.rerun()
        st.caption(example["message"])

with left:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            if message["role"] == "assistant" and isinstance(message["content"], dict):
                render_assistant_payload(message["content"])
            else:
                st.markdown(message["content"])

    prompt = st.chat_input("输入订单、物流、退款、售后或政策问题")
    if st.session_state.pending_prompt:
        prompt = st.session_state.pending_prompt
        st.session_state.pending_prompt = ""

    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        try:
            payload = post_chat(prompt, st.session_state.session_id, user_id or None)
        except requests.RequestException as exc:
            payload = {
                "answer": f"请求后端失败：{exc}",
                "intent": "backend_error",
                "tool_name": None,
                "missing_slots": [],
                "requires_human": False,
                "slots": {},
                "debug": {},
            }
        st.session_state.messages.append({"role": "assistant", "content": payload})
        st.rerun()
