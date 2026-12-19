"""Typed event definitions."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import cast

MAX_JSON_DEPTH = 64


def _empty_payload() -> dict[str, object]:
    return {}


def exceeds_json_depth(value: object, max_depth: int = MAX_JSON_DEPTH) -> bool:
    """Return True when a decoded JSON value nests deeper than ``max_depth``.

    Walks the structure iteratively so hostile input cannot exhaust the
    interpreter stack while the depth is being measured.
    """
    stack: list[tuple[object, int]] = [(value, 1)]
    while stack:
        current, depth = stack.pop()
        if depth > max_depth:
            return True
        if isinstance(current, dict):
            stack.extend((item, depth + 1) for item in cast(dict[object, object], current).values())
        elif isinstance(current, list):
            stack.extend((item, depth + 1) for item in cast(list[object], current))
    return False


@dataclass(frozen=True, slots=True)
class Event:
    """Immutable event name, JSON-compatible payload, and occurrence timestamp."""

    name: str
    payload: dict[str, object] = field(default_factory=_empty_payload)
    occurred_at: datetime = field(default_factory=lambda: datetime.now(UTC))


def decode_occurred_at(value: object) -> datetime:
    """Parse a timezone-aware ISO timestamp, or use the current UTC time."""
    if isinstance(value, str):
        try:
            parsed = datetime.fromisoformat(value)
        except ValueError:
            pass
        else:
            if parsed.tzinfo is not None and parsed.utcoffset() is not None:
                return parsed
    return datetime.now(UTC)
