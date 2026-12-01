"""Tests for typing_utils.debug_type_hint."""

from __future__ import annotations

from datetime import date, datetime
from typing import Annotated, Any

from typing_utils.debug_type_hint import collect_type_debug_info, log_type_debug_info


def test_collect_type_debug_info_includes_compare_types() -> None:
    """collect_type_debug_info should report identity and subclass checks vs compare_types."""
    info = collect_type_debug_info(date, compare_types=(date, datetime))

    assert info["isinstance_type"] is True
    assert info["value_id"] == id(date)
    assert info["typing_origin_repr"] == repr(None)
    assert info["typing_args_repr"] == []

    assert info["compare_types"]["datetime.date"] == {
        "compare_id": id(date),
        "eq": True,
        "is": True,
        "isinstance": False,
        "issubclass": True,
    }
    assert info["compare_types"]["datetime.datetime"]["is"] is False
    assert info["compare_types"]["datetime.datetime"]["issubclass"] is False
    assert info["compare_types"]["issubclass_any"] is True


def test_collect_type_debug_info_for_annotated_union() -> None:
    """collect_type_debug_info should capture origin/args for Annotated unions."""
    type_hint: Any = Annotated[int | None, "x"]
    info = collect_type_debug_info(type_hint)

    assert info["isinstance_type"] is False
    assert info["compare_types"] == {}
    assert "Annotated" in info["typing_origin_repr"]
    # Python 3.10 may normalize Annotated[int | None, ...] args to typing.Optional[int].
    assert info["typing_args_repr"][0] in (repr(int | None), "typing.Optional[int]")
    assert info["typing_args_repr"][1] == repr("x")
    assert info["value_type_name"] == "typing._AnnotatedAlias"


def test_collect_type_debug_info_sketchy_non_class_value() -> None:
    """Non-class values should not blow up issubclass compares; labels stay readable."""
    info = collect_type_debug_info(int | None, compare_types=(date,))

    assert info["isinstance_type"] is False
    assert info["compare_types"]["datetime.date"] == {
        "compare_id": id(date),
        "eq": False,
        "is": False,
        "isinstance": False,
        "issubclass": False,
    }
    # Python 3.15+ may report typing.Union instead of types.UnionType for int | None.
    assert info["value_type_name"] in ("types.UnionType", "typing.Union")


def test_log_type_debug_info_returns_same_dict() -> None:
    """log_type_debug_info should return the collected debug dict."""
    info = log_type_debug_info(str, compare_types=(str,), message="str type debug")

    assert info["value_id"] == id(str)
    assert info["compare_types"]["builtins.str"]["is"] is True
