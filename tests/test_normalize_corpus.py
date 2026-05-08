import importlib.util
from pathlib import Path


def load_normalize_module():
    script_path = Path(__file__).resolve().parents[1] / "scripts" / "normalize_corpus.py"
    spec = importlib.util.spec_from_file_location("normalize_corpus", script_path)
    assert spec is not None
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_map_intent_refund() -> None:
    module = load_normalize_module()

    assert module.map_intent("refund_status", "returns") == "refund_return"


def test_extract_order_id() -> None:
    module = load_normalize_module()

    assert module.extract_order_id("Please check order #ORD-47172") == "ORD-47172"


def test_capability_mapping_complaint() -> None:
    module = load_normalize_module()

    assert module.map_capability_intent("complaint_handling", "quality_issue", "customer_support") == "complaint_dispute"


def test_parse_mixed_tool_response() -> None:
    module = load_normalize_module()
    response = '{"name": "log_complaint", "arguments": {"order_id": "ORD-59948"}}\nLogged.'

    assert module.parse_response_json(response)["name"] == "log_complaint"
