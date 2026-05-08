"""Validation helpers for normalized internal datasets."""

from collections.abc import Iterable


def require_fields(record: dict[str, object], required_fields: Iterable[str]) -> None:
    """Raise a ValueError when a record misses required fields."""

    missing = [field for field in required_fields if field not in record or record[field] in (None, "")]
    if missing:
        raise ValueError(f"Missing required fields: {', '.join(missing)}")
