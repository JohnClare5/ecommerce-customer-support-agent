from ecommerce_support_shared.schemas import ToolEvalCase


def test_tool_eval_case_schema() -> None:
    case = ToolEvalCase.model_validate(
        {
            "case_id": "tool_001",
            "query": "Track order ORD-10001",
            "expected_tool": "get_order_status",
            "expected_params": {"order_id": "ORD-10001"},
            "expected_result_type": "order_status",
        }
    )

    assert case.expected_params["order_id"] == "ORD-10001"
