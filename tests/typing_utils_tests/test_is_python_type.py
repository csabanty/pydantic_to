"""Tests for typing_utils.is_python_type."""

from __future__ import annotations

from collections import Counter, deque
from collections.abc import Callable, Iterable, Mapping, MutableSequence, Sequence
from datetime import date, datetime
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Any, Literal, Optional, Union, get_origin

import pytest
from pydantic import (
    AmqpDsn,
    AnyHttpUrl,
    AnyUrl,
    AwareDatetime,
    BaseModel,
    ByteSize,
    FutureDate,
    FutureDatetime,
    MongoDsn,
    NaiveDatetime,
    PastDate,
    PastDatetime,
)

from typing_utils import (
    is_any_type,
    is_any_type_hint,
    is_bool_type,
    is_bool_type_hint,
    is_bytes_type,
    is_bytes_type_hint,
    is_callable_type,
    is_callable_type_hint,
    is_complex_type,
    is_complex_type_hint,
    is_dataclass_type,
    is_date_only_type_hint,
    is_date_type,
    is_datetime_type,
    is_datetime_type_hint,
    is_decimal_type,
    is_decimal_type_hint,
    is_dict_type,
    is_dict_type_hint,
    is_enum_type,
    is_float_type,
    is_float_type_hint,
    is_int_type,
    is_int_type_hint,
    is_list_type,
    is_list_type_hint,
    is_literal_type,
    is_path_type,
    is_pydantic_model_type,
    is_pydantic_type_hint,
    is_set_type,
    is_set_type_hint,
    is_str_type,
    is_str_type_hint,
    is_url_type,
    is_url_type_hint,
)
from typing_utils_fixtures.supported_type_cases import (
    SUPPORTED_TYPE_CASES,
    SupportedExampleEnum,
    SupportedExampleStrEnum,
    SupportedNestedModel,
    SupportedPydanticDataclass,
    SupportedStdDataclass,
    SupportedTypeCase,
)


class _HintNestedModel(BaseModel):
    """Nested model for is_python_type tests."""

    flag: bool


# python_type, expected predicate name -> bool for concrete is_*_type checks
_CONCRETE_CASES: tuple[tuple[object, str, bool], ...] = (
    # Negatives that must not match the named predicate
    (AmqpDsn, "url", True),
    (Any, "any", True),
    (AnyHttpUrl, "url", True),
    (AnyUrl, "url", True),
    (AwareDatetime, "datetime", True),
    (BaseModel, "model", True),
    (ByteSize, "int", True),
    (Callable, "callable", True),
    (Callable[[int], str], "callable", True),
    (Counter, "dict", True),
    (Counter[str], "dict", True),
    (Decimal, "decimal", True),
    (Fraction, "decimal", True),
    (FutureDate, "date", True),
    (FutureDatetime, "datetime", True),
    (Iterable[str], "list", True),
    (Literal["a", "b"], "literal", True),
    (Mapping[str, float], "dict", True),
    (Mapping[str, float], "list", False),
    (MongoDsn, "url", True),
    (MutableSequence[str], "list", True),
    (Sequence[str], "list", True),
    (Path, "path", True),
    (PastDate, "date", True),
    (PastDatetime, "datetime", True),
    (NaiveDatetime, "datetime", True),
    (SupportedExampleEnum, "enum", True),
    (SupportedExampleEnum, "str", True),
    (SupportedExampleStrEnum, "enum", True),
    (SupportedExampleStrEnum, "str", True),
    (SupportedNestedModel, "model", True),
    (SupportedPydanticDataclass, "dataclass", True),
    (SupportedStdDataclass, "dataclass", True),
    (SupportedStdDataclass, "model", False),
    (_HintNestedModel, "model", True),
    (bool, "bool", True),
    (bool, "int", False),
    (bytes, "bytes", True),
    (complex, "complex", True),
    (date, "date", True),
    (date, "datetime", False),
    (datetime, "date", False),
    (datetime, "datetime", True),
    (deque, "list", True),
    (deque[str], "list", True),
    (dict, "dict", True),
    (dict[str, int], "dict", True),
    (float, "float", True),
    (frozenset, "set", True),
    (frozenset[str], "set", True),
    (int, "int", True),
    (int, "model", False),
    (list, "list", True),
    (list[str], "list", True),
    (list[str], "set", False),
    (set, "set", True),
    (set[int], "list", False),
    (set[int], "set", True),
    (str, "enum", False),
    (str, "literal", False),
    (str, "path", False),
    (str, "str", True),
    (str, "url", False),
)

_PREDICATES: dict[str, Any] = {
    "any": is_any_type,
    "bool": is_bool_type,
    "bytes": is_bytes_type,
    "callable": is_callable_type,
    "complex": is_complex_type,
    "dataclass": is_dataclass_type,
    "date": is_date_type,
    "datetime": is_datetime_type,
    "decimal": is_decimal_type,
    "dict": is_dict_type,
    "enum": is_enum_type,
    "float": is_float_type,
    "int": is_int_type,
    "list": is_list_type,
    "literal": is_literal_type,
    "model": is_pydantic_model_type,
    "path": is_path_type,
    "set": is_set_type,
    "str": is_str_type,
    "url": is_url_type,
}

_HINT_PREDICATES: dict[str, Any] = {
    "any": is_any_type_hint,
    "bool": is_bool_type_hint,
    "bytes": is_bytes_type_hint,
    "callable": is_callable_type_hint,
    "complex": is_complex_type_hint,
    "date": is_date_only_type_hint,
    "datetime": is_datetime_type_hint,
    "decimal": is_decimal_type_hint,
    "dict": is_dict_type_hint,
    "float": is_float_type_hint,
    "int": is_int_type_hint,
    "list": is_list_type_hint,
    "model": is_pydantic_type_hint,
    "set": is_set_type_hint,
    "str": is_str_type_hint,
    "url": is_url_type_hint,
}


@pytest.mark.parametrize(
    ("python_type", "predicate_name", "expected"),
    _CONCRETE_CASES,
    ids=[
        f"{predicate_name}-{expected}-{python_type!r}"
        for python_type, predicate_name, expected in _CONCRETE_CASES
    ],
)
def test_is_python_type_predicates(
    python_type: object,
    predicate_name: str,
    expected: bool,
) -> None:
    """is_*_type predicates should classify concrete Python/Pydantic types."""
    assert _PREDICATES[predicate_name](python_type) is expected


@pytest.mark.parametrize(
    ("type_hint", "predicate_name", "expected"),
    [
        (AmqpDsn | None, "url", True),
        (Annotated[AwareDatetime, "x"], "datetime", True),
        (Annotated[Optional[bool], "x"], "bool", True),  # noqa: UP045 (intentionally cover legacy optionals)
        (Annotated[Optional[list[str]], "x"], "list", True),  # noqa: UP045
        (Annotated[Optional[str], "x"], "str", True),  # noqa: UP045
        (Annotated[Union[list[str], None], "x"], "list", True),  # noqa: UP007 (intentionally cover legacy unions)
        (Annotated[Union[str, None], "x"], "str", True),  # noqa: UP007
        (Annotated[bool | None, "x"], "bool", True),
        (Annotated[bytes, "x"] | None, "bytes", True),
        (Annotated[complex, "x"], "complex", True),
        (Annotated[date, "x"], "date", True),
        (Annotated[dict[str, int], "x"], "dict", True),
        (Annotated[int, "x"], "int", True),
        (Annotated[list[str] | None, "x"], "list", True),
        (Annotated[set[int], "x"], "set", True),
        (Annotated[str | None, "x"], "str", True),
        (Callable[[int], str] | None, "callable", True),
        (Counter[str] | None, "dict", True),
        (Decimal | None, "decimal", True),
        (Fraction | None, "decimal", True),
        (Optional[AmqpDsn], "url", True),  # noqa: UP045
        (Optional[Callable[[int], str]], "callable", True),  # noqa: UP045
        (Optional[Counter[str]], "dict", True),  # noqa: UP045
        (Optional[Decimal], "decimal", True),  # noqa: UP045
        (Optional[Fraction], "decimal", True),  # noqa: UP045
        (Optional[SupportedNestedModel], "model", True),  # noqa: UP045
        (Optional[date], "date", True),  # noqa: UP045
        (Optional[datetime], "datetime", True),  # noqa: UP045
        (Optional[float], "float", True),  # noqa: UP045
        (Optional[frozenset[str]], "set", True),  # noqa: UP045
        (Optional[int], "int", True),  # noqa: UP045
        (SupportedNestedModel | None, "model", True),
        (Union[AmqpDsn, None], "url", True),  # noqa: UP007
        (Union[Callable[[int], str], None], "callable", True),  # noqa: UP007
        (Union[Counter[str], None], "dict", True),  # noqa: UP007
        (Union[Decimal, None], "decimal", True),  # noqa: UP007
        (Union[Fraction, None], "decimal", True),  # noqa: UP007
        (Union[SupportedNestedModel, None], "model", True),  # noqa: UP007
        (Union[date, None], "date", True),  # noqa: UP007
        (Union[datetime, None], "datetime", True),  # noqa: UP007
        (Union[float, None], "float", True),  # noqa: UP007
        (Union[frozenset[str], None], "set", True),  # noqa: UP007
        (Union[int, None], "int", True),  # noqa: UP007
        (date | None, "date", True),
        (datetime | None, "datetime", True),
        (float | None, "float", True),
        (frozenset[str] | None, "set", True),
        (int | None, "int", True),
        # Still-wrapped inputs must be False for concrete is_*_type (no unwrap).
        (Optional[int], "int_concrete_false", False),  # noqa: UP045
        (Union[int, None], "int_concrete_false", False),  # noqa: UP007
        (int | None, "int_concrete_false", False),
    ],
)
def test_is_python_type_hint_predicates(
    type_hint: object,
    predicate_name: str,
    expected: bool,
) -> None:
    """is_*_type_hint predicates should unwrap Optional/Annotated before classifying."""
    if predicate_name == "int_concrete_false":
        assert is_int_type(type_hint) is False
        return

    assert _HINT_PREDICATES[predicate_name](type_hint) is expected


@pytest.mark.parametrize(
    ("type_hint", "expected"),
    [
        (Annotated[date, "x"], True),
        (Annotated[datetime, "x"], False),
        (AwareDatetime, False),
        (FutureDate, True),
        (FutureDatetime, False),
        (NaiveDatetime, False),
        (PastDate, True),
        (PastDatetime, False),
        (date, True),
        (date | None, True),
        (datetime, False),
    ],
)
def test_is_date_only_type_hint(type_hint: object, expected: bool) -> None:
    """is_date_only_type_hint should match date/FutureDate/PastDate and reject datetime markers."""
    assert is_date_only_type_hint(type_hint) is expected


@pytest.mark.parametrize(
    ("python_type", "expected"),
    [
        (Annotated[int, "x"], False),
        (ByteSize, True),
        (bool, False),
        (float, False),
        (int, True),
    ],
)
def test_is_int_type_excludes_bool(python_type: object, expected: bool) -> None:
    """is_int_type should include int subclasses but never bool."""
    assert is_int_type(python_type) is expected


@pytest.mark.parametrize(
    "case",
    SUPPORTED_TYPE_CASES,
    ids=[case.field_name for case in SUPPORTED_TYPE_CASES],
)
def test_is_python_type_supported_registry_unwrapped(case: SupportedTypeCase) -> None:
    """Concrete is_*_type checks should match each SupportedTypeCase.unwrapped_type."""
    unwrapped = case.unwrapped_type

    assert is_any_type(unwrapped) is (unwrapped is Any)
    assert is_bool_type(unwrapped) is (unwrapped is bool)
    assert is_bytes_type(unwrapped) is (unwrapped is bytes)
    assert is_callable_type(unwrapped) is (
        unwrapped is Callable or get_origin(unwrapped) is Callable
    )
    assert is_complex_type(unwrapped) is (unwrapped is complex)
    assert is_date_type(unwrapped) is (
        unwrapped is date or unwrapped is FutureDate or unwrapped is PastDate
    )
    assert is_datetime_type(unwrapped) is (
        unwrapped is datetime
        or unwrapped is AwareDatetime
        or unwrapped is FutureDatetime
        or unwrapped is NaiveDatetime
        or unwrapped is PastDatetime
    )
    assert is_decimal_type(unwrapped) is (unwrapped is Decimal or unwrapped is Fraction)
    assert is_float_type(unwrapped) is (unwrapped is float)
    assert is_str_type(unwrapped) is (
        unwrapped is str or (isinstance(unwrapped, type) and issubclass(unwrapped, str))
    )
    assert is_dataclass_type(unwrapped) is case.is_dataclass
    assert is_pydantic_model_type(unwrapped) is case.is_pydantic
