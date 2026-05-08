"""Normalize raw datasets into internal JSONL corpus files."""

from __future__ import annotations

import argparse
import json
import re
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from datasets import DatasetDict, load_from_disk

ROOT = Path(__file__).resolve().parents[1]

KNOWLEDGE_OUTPUT = ROOT / "data/processed/knowledge_base/knowledge_base.v1.jsonl"
CONVERSATION_OUTPUT = ROOT / "data/processed/conversation_cases/conversation_cases.v1.jsonl"
TOOL_EVAL_OUTPUT = ROOT / "data/processed/tool_eval/tool_eval.v1.jsonl"

RAW_PATHS = {
    "dltdojo": ROOT / "data/raw/faq/dltdojo_ecommerce_faq",
    "rjac": ROOT / "data/raw/support_qa/rjac_ecommerce_customer_support_qa",
    "bitext": ROOT / "data/raw/support_qa/bitext_retail_ecommerce",
    "ataur77": ROOT / "data/raw/support_qa/ataur77_ecommerce_customer_support",
    "rescommons": ROOT / "data/raw/tool_eval/rescommons_full_ecom_chatbot",
}

ORDER_RE = re.compile(r"\bORD[-_]?\d+\b", re.IGNORECASE)
LOGISTICS_RE = re.compile(r"\b(?:TRK|TRACK|SHIP)[-_]?\d+\b", re.IGNORECASE)


def load_split(path: Path, split: str = "train") -> Any:
    """Load a Hugging Face dataset split from disk."""

    dataset = load_from_disk(str(path))
    if isinstance(dataset, DatasetDict):
        return dataset[split]
    return dataset


def write_jsonl(path: Path, rows: Iterable[dict[str, Any]]) -> int:
    """Write dictionaries as JSONL and return the number of records."""

    path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with path.open("w", encoding="utf-8") as file:
        for row in rows:
            file.write(json.dumps(row, ensure_ascii=False) + "\n")
            count += 1
    return count


def normalize_category(value: str | None) -> str:
    """Normalize source categories into MVP-oriented labels."""

    text = (value or "").lower()
    if any(token in text for token in ["refund", "return", "exchange"]):
        return "refund"
    if any(token in text for token in ["delivery", "shipping", "shipment", "tracking"]):
        return "shipping"
    if "order" in text:
        return "order"
    if any(token in text for token in ["payment", "invoice"]):
        return "payment"
    if any(token in text for token in ["account", "login"]):
        return "account"
    if any(token in text for token in ["complaint", "quality", "issue"]):
        return "after_sales"
    return "general"


def map_intent(value: str | None, category: str | None = None) -> str:
    """Map source labels into internal MVP intent labels."""

    text = f"{value or ''} {category or ''}".lower()
    if any(token in text for token in ["refund", "return", "exchange"]):
        return "refund_return"
    if any(token in text for token in ["delivery", "shipping", "shipment", "tracking"]):
        return "shipping_status"
    if "order" in text:
        return "order_status"
    if any(token in text for token in ["complaint", "human", "agent", "handoff", "quality"]):
        return "complaint_dispute"
    if any(token in text for token in ["policy", "faq", "invoice", "payment"]):
        return "faq_policy"
    return "other"


def map_capability_intent(capability: str | None, intent: str | None, category: str | None) -> str:
    """Map source capability labels into internal MVP intent labels."""

    capability_map = {
        "return_refund": "refund_return",
        "exchange_request": "refund_return",
        "order_cancellation": "order_status",
        "order_status": "order_status",
        "payment_issues": "faq_policy",
        "faq_answering": "faq_policy",
        "complaint_handling": "complaint_dispute",
        "human_handoff": "complaint_dispute",
    }
    if capability in capability_map:
        return capability_map[capability]
    return map_intent(intent, category)


def risk_from_urgency(value: str | None) -> str:
    """Convert source urgency labels into internal risk labels."""

    text = (value or "").lower()
    if text in {"immediate", "high"}:
        return "high"
    if text == "medium":
        return "medium"
    return "low"


def extract_order_id(text: str) -> str | None:
    """Extract a simple order id from text."""

    match = ORDER_RE.search(text)
    return match.group(0).upper() if match else None


def expected_tool_for_intent(intent: str) -> str:
    """Map internal intent to expected MVP tool name."""

    if intent == "order_status":
        return "get_order_status"
    if intent == "shipping_status":
        return "get_shipping_status"
    if intent == "refund_return":
        return "get_refund_status"
    if intent == "complaint_dispute":
        return "create_support_ticket"
    return "search_policy_docs"


def parse_response_json(text: str) -> dict[str, Any] | None:
    """Parse JSON from a tool-call or mixed response payload."""

    try:
        payload = json.loads(text)
        return payload if isinstance(payload, dict) else None
    except json.JSONDecodeError:
        pass

    first_line = text.strip().splitlines()[0] if text.strip() else ""
    try:
        payload = json.loads(first_line)
        return payload if isinstance(payload, dict) else None
    except json.JSONDecodeError:
        return None


def normalize_dltdojo_knowledge() -> list[dict[str, Any]]:
    """Convert dltdojo FAQ rows into knowledge base documents."""

    dataset = load_split(RAW_PATHS["dltdojo"])
    rows: list[dict[str, Any]] = []
    for index, row in enumerate(dataset, start=1):
        question = row.get("question") or ""
        answer = row.get("answer") or ""
        if not question.strip() or not answer.strip():
            continue
        rows.append(
            {
                "doc_id": f"dltdojo_faq_{index:04d}",
                "doc_type": "faq",
                "title": question.strip(),
                "content": f"Q: {question.strip()}\nA: {answer.strip()}",
                "category": normalize_category(question),
                "language": "en",
                "source": "dltdojo/ecommerce-faq-chatbot-dataset",
                "version": "v1",
                "question": question.strip(),
                "answer": answer.strip(),
                "metadata": {"q_hant": row.get("q_hant"), "a_hant": row.get("a_hant")},
            }
        )
    return rows


def normalize_rjac_knowledge() -> list[dict[str, Any]]:
    """Convert rjac QA summaries into knowledge base documents."""

    dataset = load_split(RAW_PATHS["rjac"])
    rows: list[dict[str, Any]] = []
    for index, row in enumerate(dataset, start=1):
        qa_text = row.get("qa") or ""
        try:
            qa_payload = json.loads(qa_text)
        except json.JSONDecodeError:
            continue
        for item_index, item in enumerate(qa_payload.get("knowledge", []), start=1):
            question = item.get("customer_summary_question") or ""
            answer = item.get("agent_summary_solution") or ""
            if not question.strip() or not answer.strip():
                continue
            category = normalize_category(row.get("issue_category_sub_category"))
            rows.append(
                {
                    "doc_id": f"rjac_qa_{index:04d}_{item_index:02d}",
                    "doc_type": "support_qa",
                    "title": question.strip(),
                    "content": f"Q: {question.strip()}\nA: {answer.strip()}",
                    "category": category,
                    "language": "en",
                    "source": "rjac/e-commerce-customer-support-qa",
                    "version": "v1",
                    "question": question.strip(),
                    "answer": answer.strip(),
                    "metadata": {
                        "issue_area": row.get("issue_area"),
                        "issue_category": row.get("issue_category"),
                        "issue_sub_category": row.get("issue_sub_category"),
                        "product_category": row.get("product_category"),
                    },
                }
            )
    return rows


def normalize_bitext_knowledge(limit: int = 3000) -> list[dict[str, Any]]:
    """Convert selected Bitext rows into FAQ-style knowledge documents."""

    dataset = load_split(RAW_PATHS["bitext"])
    allowed_categories = {"RETURNS", "DELIVERY", "ORDER", "PAYMENT"}
    rows: list[dict[str, Any]] = []
    for row in dataset:
        category = row.get("category")
        if category not in allowed_categories:
            continue
        question = row.get("instruction") or ""
        answer = row.get("response") or ""
        if not question.strip() or not answer.strip():
            continue
        rows.append(
            {
                "doc_id": f"bitext_{len(rows) + 1:05d}",
                "doc_type": "faq",
                "title": question.strip()[:120],
                "content": f"Q: {question.strip()}\nA: {answer.strip()}",
                "category": normalize_category(category),
                "language": "en",
                "source": "bitext/Bitext-retail-ecommerce-llm-chatbot-training-dataset",
                "version": "v1",
                "question": question.strip(),
                "answer": answer.strip(),
                "metadata": {"intent": row.get("intent"), "category": category, "tags": row.get("tags")},
            }
        )
        if len(rows) >= limit:
            break
    return rows


def normalize_rjac_conversations(limit: int = 500) -> list[dict[str, Any]]:
    """Convert rjac full conversations into conversation cases."""

    dataset = load_split(RAW_PATHS["rjac"])
    rows: list[dict[str, Any]] = []
    for index, row in enumerate(dataset, start=1):
        conversation = row.get("conversation") or ""
        if not conversation.strip():
            continue
        intent = map_intent(row.get("issue_category_sub_category"), row.get("issue_area"))
        rows.append(
            {
                "case_id": f"rjac_case_{index:04d}",
                "intent": intent,
                "risk_level": "medium" if row.get("issue_complexity") == "medium" else "low",
                "turns": [{"role": "user", "text": conversation.strip()}],
                "expected_action": expected_tool_for_intent(intent),
                "slots": {},
                "user_profile": {
                    "customer_sentiment": row.get("customer_sentiment"),
                    "product_category": row.get("product_category"),
                },
                "notes": "Source conversation kept as one text block for MVP routing and retrieval tests.",
            }
        )
        if len(rows) >= limit:
            break
    return rows


def normalize_ataur77_conversations(limit: int = 500) -> list[dict[str, Any]]:
    """Convert Ataur77 complaints into conversation cases."""

    dataset = load_split(RAW_PATHS["ataur77"])
    rows: list[dict[str, Any]] = []
    for index, row in enumerate(dataset, start=1):
        text = row.get("Complaint") or ""
        if not text.strip():
            continue
        category = row.get("Category")
        intent = map_intent(category, category)
        rows.append(
            {
                "case_id": f"ataur77_case_{index:04d}",
                "intent": intent,
                "risk_level": risk_from_urgency(row.get("Urgency")),
                "turns": [{"role": "user", "text": text.strip()}],
                "expected_action": expected_tool_for_intent(intent),
                "slots": {},
                "user_profile": {},
                "notes": f"Source category={category}; urgency={row.get('Urgency')}",
            }
        )
        if len(rows) >= limit:
            break
    return rows


def normalize_rescommons_tool_eval(limit: int = 300) -> list[dict[str, Any]]:
    """Convert selected rescommons tool-call rows into tool eval cases."""

    dataset = load_split(RAW_PATHS["rescommons"])
    allowed_capabilities = {
        "return_refund",
        "order_status",
        "payment_issues",
        "exchange_request",
        "order_cancellation",
        "human_handoff",
        "complaint_handling",
        "faq_answering",
    }
    rows: list[dict[str, Any]] = []
    for row in dataset:
        if row.get("response_type") not in {"tool_call", "mixed"}:
            continue
        capability = row.get("capability")
        if capability not in allowed_capabilities:
            continue
        prompt = row.get("prompt") or ""
        response = parse_response_json(row.get("response") or "")
        if response is None:
            continue
        source_tool = response.get("name")
        arguments = response.get("arguments") or {}
        intent = map_capability_intent(capability, row.get("intent"), row.get("intent_category"))
        order_id = arguments.get("order_id") or extract_order_id(prompt)
        expected_params: dict[str, Any] = {}
        if order_id:
            expected_params["order_id"] = order_id
        expected_tool = expected_tool_for_intent(intent)
        rows.append(
            {
                "case_id": f"rescommons_tool_{len(rows) + 1:04d}",
                "query": prompt.strip(),
                "expected_tool": expected_tool,
                "expected_params": expected_params,
                "expected_result_type": intent,
                "intent": intent,
                "risk_level": "high" if intent == "complaint_dispute" else "low",
                "notes": (
                    f"source_id={row.get('id')}; source_tool={source_tool}; "
                    f"capability={capability}; original_args={json.dumps(arguments)}"
                ),
            }
        )
        if len(rows) >= limit:
            break
    return rows


def normalize_ataur77_tool_eval(limit: int = 100) -> list[dict[str, Any]]:
    """Create simple tool-routing eval rows from complaint examples."""

    dataset = load_split(RAW_PATHS["ataur77"])
    rows: list[dict[str, Any]] = []
    for row in dataset:
        text = row.get("Complaint") or ""
        if not text.strip():
            continue
        category = row.get("Category")
        intent = map_intent(category, category)
        if intent not in {"shipping_status", "refund_return", "order_status", "complaint_dispute"}:
            continue
        rows.append(
            {
                "case_id": f"ataur77_tool_{len(rows) + 1:04d}",
                "query": text.strip(),
                "expected_tool": expected_tool_for_intent(intent),
                "expected_params": {},
                "expected_result_type": intent,
                "intent": intent,
                "risk_level": risk_from_urgency(row.get("Urgency")),
                "notes": f"synthetic tool eval from Ataur77; category={category}; urgency={row.get('Urgency')}",
            }
        )
        if len(rows) >= limit:
            break
    return rows


def validate_required(rows: Iterable[dict[str, Any]], required_fields: list[str], label: str) -> None:
    """Validate required fields for normalized rows."""

    for index, row in enumerate(rows, start=1):
        missing = [field for field in required_fields if row.get(field) in (None, "", [])]
        if missing:
            raise ValueError(f"{label} row {index} missing fields: {missing}")


def main() -> None:
    """Build all normalized corpus files."""

    parser = argparse.ArgumentParser(description="Normalize raw corpus datasets.")
    parser.add_argument("--bitext-limit", type=int, default=3000)
    parser.add_argument("--conversation-limit", type=int, default=500)
    parser.add_argument("--tool-eval-limit", type=int, default=300)
    args = parser.parse_args()

    knowledge_rows = [
        *normalize_dltdojo_knowledge(),
        *normalize_rjac_knowledge(),
        *normalize_bitext_knowledge(limit=args.bitext_limit),
    ]
    conversation_rows = [
        *normalize_rjac_conversations(limit=args.conversation_limit),
        *normalize_ataur77_conversations(limit=args.conversation_limit),
    ]
    tool_eval_rows = [
        *normalize_rescommons_tool_eval(limit=args.tool_eval_limit),
        *normalize_ataur77_tool_eval(limit=100),
    ]

    validate_required(
        knowledge_rows,
        ["doc_id", "doc_type", "title", "content", "category", "language", "source", "version"],
        "knowledge_base",
    )
    validate_required(
        conversation_rows,
        ["case_id", "intent", "risk_level", "turns", "expected_action"],
        "conversation_cases",
    )
    validate_required(
        tool_eval_rows,
        ["case_id", "query", "expected_tool", "expected_params", "expected_result_type"],
        "tool_eval",
    )

    counts = {
        "knowledge_base": write_jsonl(KNOWLEDGE_OUTPUT, knowledge_rows),
        "conversation_cases": write_jsonl(CONVERSATION_OUTPUT, conversation_rows),
        "tool_eval": write_jsonl(TOOL_EVAL_OUTPUT, tool_eval_rows),
    }
    print(json.dumps(counts, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
