"""Helpers for inspecting and debugging Python/Pydantic type hints.

These are intentionally not on the hot path. Import and call them when diagnosing
type-hint unwrap/classification bugs; they do a lot of reflection.
"""

from __future__ import annotations

from collections.abc import Sequence
from logging import getLogger
from typing import Any, get_args, get_origin

_LOG = getLogger(__name__)


def collect_type_debug_info(
    value: Any,
    *,
    compare_types: Sequence[type[Any]] = (),
) -> dict[str, Any]:
    """Build a diagnostic dict describing value and optional comparison types.

    Useful when identity/issubclass/origin behavior for a hint looks wrong.
    Does a lot of reflection; prefer not to call on hot paths.

    Examples:
        collect_type_debug_info(int | None)
        collect_type_debug_info(Annotated[date, 'x'], compare_types=(date, datetime))
    """
    compare_debug: dict[str, Any] = {}
    for compare_type in compare_types:
        label = _type_name(compare_type)
        compare_debug[label] = {
            "compare_id": id(compare_type),
            "eq": value == compare_type,
            "is": value is compare_type,
            "isinstance": isinstance(value, compare_type),
            "issubclass": _safe_issubclass(value, compare_type),
        }

    if len(compare_types) > 1:
        compare_debug["issubclass_any"] = _safe_issubclass(value, tuple(compare_types))

    return {
        "compare_types": compare_debug,
        "isinstance_type": isinstance(value, type),
        "slop__module": getattr(value, "__module__", None),
        "slop__mro": (
            [f"{c.__module__}.{c.__qualname__}" for c in value.__mro__]
            if isinstance(value, type)
            else None
        ),
        "slop__name": getattr(value, "__name__", None),
        "slop__qualname": getattr(value, "__qualname__", None),
        "typing_args_repr": [repr(x) for x in get_args(value)],
        "typing_origin_repr": repr(get_origin(value)),
        "value_id": id(value),
        "value_repr": repr(value),
        "value_str": str(value),
        "value_type_name": _type_name(type(value)),
        "value_type_repr": repr(type(value)),
    }


def log_type_debug_info(
    value: Any,
    *,
    compare_types: Sequence[type[Any]] = (),
    message: str = "type debug info",
) -> dict[str, Any]:
    """Collect type debug info and emit it via the module logger.

    Returns the same dict so callers can inspect or assert in a debugger.
    """
    info = collect_type_debug_info(value, compare_types=compare_types)
    _LOG.debug(message, extra=info)
    return info


def _safe_issubclass(obj: Any, cls: type[Any] | tuple[type[Any], ...]) -> bool:
    """Return issubclass(obj, cls), or False when obj is not a class."""
    try:
        return issubclass(obj, cls)
    except TypeError:
        return False


def _type_name(obj: Any) -> str:
    """Return a best-effort module.qualname (or repr fallback) for obj."""
    try:
        return f"{obj.__module__}.{obj.__qualname__}"
    except Exception:  # noqa: BLE001 - debug helper only; don't let formatting crash the caller
        # Debug helper: weird typing objects may lack __module__/__qualname__.
        return repr(obj)
