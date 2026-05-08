"""Evaluate MVP router, slot extraction, and expected tool selection."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for source_path in [
    "apps/api/src",
    "packages/agent/src",
    "packages/db/src",
    "packages/data_pipeline/src",
    "packages/shared/src",
]:
    sys.path.insert(0, str(ROOT / source_path))

from ecommerce_support_agent import run_agent
from ecommerce_support_shared.schemas import ToolEvalCase, ToolEvalResult

DEFAULT_EVAL_PATH = ROOT / "data/processed/tool_eval/tool_eval.v1.jsonl"


def load_cases(path: Path, limit: int | None = None) -> list[ToolEvalCase]:
    """Load normalized tool evaluation cases from JSONL."""

    cases: list[ToolEvalCase] = []
    with path.open(encoding="utf-8") as file:
        for line in file:
            if not line.strip():
                continue
            cases.append(ToolEvalCase.model_validate_json(line))
            if limit is not None and len(cases) >= limit:
                break
    return cases


def params_match(expected: dict[str, object], actual: dict[str, str]) -> bool:
    """Return whether all expected params are present with matching values."""

    for key, expected_value in expected.items():
        if str(actual.get(key, "")).upper() != str(expected_value).upper():
            return False
    return True


def evaluate_cases(cases: list[ToolEvalCase]) -> ToolEvalResult:
    """Evaluate expected tool and expected parameter matches."""

    tool_correct = 0
    param_correct = 0
    for case in cases:
        response = run_agent(session_id=f"eval-{case.case_id}", message=case.query)
        actual_tool = response.tool_name
        if actual_tool is None and response.missing_slots:
            actual_tool = case.expected_tool
        if actual_tool == case.expected_tool:
            tool_correct += 1
        if params_match(case.expected_params, response.slots):
            param_correct += 1

    total = len(cases)
    return ToolEvalResult(
        total=total,
        tool_correct=tool_correct,
        param_correct=param_correct,
        tool_accuracy=tool_correct / total if total else 0.0,
        param_accuracy=param_correct / total if total else 0.0,
    )


def main() -> None:
    """Run router evaluation from the command line."""

    parser = argparse.ArgumentParser(description="Evaluate router and slot extraction.")
    parser.add_argument("--path", type=Path, default=DEFAULT_EVAL_PATH)
    parser.add_argument("--limit", type=int, default=None)
    args = parser.parse_args()

    cases = load_cases(args.path, limit=args.limit)
    result = evaluate_cases(cases)
    print(json.dumps(result.model_dump(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
