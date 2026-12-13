"""Tests for pydantic_to.dtos.internal_dtos."""

from __future__ import annotations

import sys
from collections.abc import Callable
from datetime import date, datetime
from decimal import Decimal
from fractions import Fraction
from itertools import permutations
from typing import Annotated, Any, Literal, Union

import pytest
from pydantic import PositiveInt, SecretBytes, SecretStr

from pydantic_to.dtos.internal_dtos import PtType
from pydantic_to_fixtures import (
    SUPPORTED_DATACLASS_TYPE_CASES,
    SUPPORTED_TYPE_CASES,
    SupportedBoolEnum,
    SupportedExampleDateEnum,
    SupportedExampleEnum,
    SupportedExampleIntEnum,
    SupportedExampleTypedDict,
    SupportedExampleTypedDictOptional,
    SupportedNestedModel,
    SupportedNewType,
    SupportedPydanticDataclass,
    SupportedStdDataclass,
    SupportedTypesModel,
)
from pydantic_to_fixtures.fixture_pt_types import PtCustomFraction
from pydantic_to_fixtures.pt_supported_type_cases import (
    PT_SUPPORTED_DATACLASS_TYPE_CASES,
    PT_SUPPORTED_TYPE_CASES,
    PtSupportedTypeCase,
)

if sys.version_info >= (3, 15):
    from typing import TypeForm
else:
    from typing_extensions import TypeForm


@pytest.mark.parametrize(
    "case",
    PT_SUPPORTED_TYPE_CASES,
    ids=[case.field_name for case in PT_SUPPORTED_TYPE_CASES],
)
def test_from_python_type(case: PtSupportedTypeCase) -> None:
    """from_python_type should map each SupportedTypeCase python_type to its PtType."""
    assert PtType.from_python_type(case.python_type) is case.pt_type


def test_from_python_type_covers_all_pt_types() -> None:
    """from_python_type registry cases should exercise every PtType value."""
    covered_pt_types = {case.pt_type for case in PT_SUPPORTED_TYPE_CASES}

    assert covered_pt_types == set(PtType)


@pytest.mark.parametrize(
    "case",
    PT_SUPPORTED_DATACLASS_TYPE_CASES,
    ids=[case.field_name for case in PT_SUPPORTED_DATACLASS_TYPE_CASES],
)
def test_from_python_type_dataclass_registry(case: PtSupportedTypeCase) -> None:
    """from_python_type should map each SupportedTypesDataclass field type to its PtType."""
    assert PtType.from_python_type(case.python_type) is case.pt_type


@pytest.mark.parametrize(
    "type_hint",
    (
        SupportedExampleDateEnum,
        SupportedExampleEnum,
        SupportedExampleIntEnum,
    ),
)
def test_from_python_type_enum_subclasses(type_hint: TypeForm[object]) -> None:
    """Enum classes keep their fixed choices even when they also match date, str, or int."""
    assert PtType.from_python_type(type_hint) is PtType.ENUM


def test_from_python_type_unexpected() -> None:
    """from_python_type should raise for non-type objects that are not schema primitives."""
    with pytest.raises(NotImplementedError, match=r"Unexpected Python type: Ellipsis"):
        PtType.from_python_type(...)  # type: ignore[arg-type]  # Deliberately exercise invalid runtime input.


@pytest.mark.parametrize(
    ("type_hint", "expected"),
    (
        (Annotated[int | str | None, "outer"], PtType.STR),
        (Union[None, str, int], PtType.STR),  # noqa: UP007 - Cover legacy unions.
        (int | Annotated[str, "inner"] | None, PtType.STR),
        (int | None, PtType.INT),
        (int | float, PtType.FLOAT),
        (int | float | None, PtType.FLOAT),
        (int | str, PtType.STR),
        (int | str | None, PtType.STR),
        (str | None, PtType.STR),
        (str | int, PtType.STR),
        (str | int | None, PtType.STR),
    ),
)
def test_from_python_type_unions(type_hint: TypeForm[object], expected: PtType) -> None:
    """Select a shared scalar representation after unwrapping union members."""
    assert PtType.from_python_type(type_hint) is expected


@pytest.mark.parametrize(
    ("type_hints", "expected"),
    (
        ((Annotated[int | float | None, "outer"],), PtType.FLOAT),
        ((Any, Any), PtType.ANY),
        ((Any, SupportedTypesModel), PtType.ANY),
        ((Any, int), PtType.ANY),
        ((Callable[[int], str], Callable[[str], int]), PtType.CALLABLE),
        ((Callable[[int], str], int), PtType.CUSTOM_OBJECT),
        ((Decimal, int), PtType.STR),
        ((Literal["a", "b"], int), PtType.STR),
        ((Literal[1, 2], int), PtType.INT),
        ((Literal[1, 2], type(None)), PtType.LITERAL),
        ((Literal[1, 2],), PtType.LITERAL),
        ((None, int), PtType.INT),
        ((None, type(None)), PtType.NONE),
        ((None,), PtType.NONE),
        ((PositiveInt, int), PtType.INT),
        ((SecretBytes, SecretStr), PtType.STR_SECRET),
        ((SecretStr, int, str), PtType.STR_SECRET),
        ((SupportedBoolEnum, int), PtType.STR),
        ((SupportedExampleEnum, int), PtType.STR),
        ((SupportedExampleEnum, type(None)), PtType.ENUM),
        ((SupportedExampleEnum,), PtType.ENUM),
        ((SupportedExampleIntEnum, float), PtType.FLOAT),
        ((SupportedExampleIntEnum, int), PtType.INT),
        (
            (SupportedExampleTypedDict, SupportedExampleTypedDict),
            PtType.TYPED_DICT,
        ),
        (
            (SupportedExampleTypedDict, SupportedExampleTypedDictOptional),
            PtType.CUSTOM_OBJECT,
        ),
        ((SupportedExampleTypedDict, str), PtType.CUSTOM_OBJECT),
        ((SupportedExampleTypedDict, type(None)), PtType.TYPED_DICT),
        ((SupportedNestedModel, SupportedTypesModel), PtType.CUSTOM_OBJECT),
        ((SupportedNewType, int), PtType.INT),
        ((SupportedStdDataclass, SupportedPydanticDataclass), PtType.CUSTOM_OBJECT),
        ((SupportedStdDataclass, SupportedStdDataclass), PtType.DATACLASS),
        ((SupportedStdDataclass, str), PtType.CUSTOM_OBJECT),
        ((SupportedTypesModel, SupportedTypesModel), PtType.PYDANTIC_MODEL),
        ((SupportedTypesModel, str), PtType.CUSTOM_OBJECT),
        ((SupportedTypesModel, type(None)), PtType.PYDANTIC_MODEL),
        ((bool, bytes), PtType.STR),
        ((bool, float), PtType.FLOAT),
        ((bool, int), PtType.INT),
        ((bool, int, float), PtType.FLOAT),
        ((bool,), PtType.BOOL),
        ((bytes, str), PtType.STR),
        ((complex, float), PtType.STR),
        ((date, datetime), PtType.DATETIME),
        ((date, int), PtType.STR),
        ((dict[str, int], dict[str, str]), PtType.CUSTOM_OBJECT),
        ((dict[str, int], type(None)), PtType.DICT),
        ((int, float), PtType.FLOAT),
        ((int, str), PtType.STR),
        ((int, type(None)), PtType.INT),
        ((int,), PtType.INT),
        ((list[int], list[int]), PtType.LIST),
        ((list[int], list[str]), PtType.CUSTOM_OBJECT),
        ((list[int], str), PtType.CUSTOM_OBJECT),
        ((list[int], type(None)), PtType.LIST),
        ((set[int], frozenset[str]), PtType.CUSTOM_OBJECT),
        ((set[int], type(None)), PtType.SET),
        ((str,), PtType.STR),
        ((type(None), type(None)), PtType.NONE),
        ((type(None),), PtType.NONE),
    ),
)
def test_from_python_types(
    type_hints: tuple[TypeForm[object], ...], expected: PtType
) -> None:
    """Widen scalar representations consistently across all input permutations."""
    for ordered_type_hints in permutations(type_hints):
        assert PtType.from_python_types(ordered_type_hints) is expected


def test_from_python_types_empty() -> None:
    """Reject empty inputs instead of silently choosing a schema type."""
    with pytest.raises(ValueError, match=r"^At least one type hint is required\.$"):
        PtType.from_python_types(())


@pytest.mark.parametrize(
    "type_hints",
    (
        (...,),
        (..., int),
        (int, ...),
    ),
)
def test_from_python_types_unexpected(type_hints: tuple[Any, ...]) -> None:
    """Unsupported members raise consistently, including when mixed with valid annotations."""
    with pytest.raises(
        NotImplementedError, match=r"^Unexpected Python type: Ellipsis$"
    ):
        PtType.from_python_types(type_hints)


@pytest.mark.parametrize(
    ("pt_type", "expected"),
    [
        (PtType.ANY, False),
        (PtType.CUSTOM_OBJECT, False),
        (PtType.DATACLASS, True),
        (PtType.DICT, False),
        (PtType.LIST, False),
        (PtType.PYDANTIC_MODEL, True),
        (PtType.STR, False),
        (PtType.TYPED_DICT, True),
    ],
)
def test_is_expandable_object(pt_type: PtType, expected: bool) -> None:
    """is_expandable_object should be True only for nested BaseModel/dataclass/TypedDict containers."""
    assert pt_type.is_expandable_object() is expected


def test_pt_supported_dataclass_type_outputs_cover_registry() -> None:
    """pydantic_to dataclass outputs must cover every SupportedTypesDataclass field_name."""
    pt_field_names = tuple(
        case.field_name for case in PT_SUPPORTED_DATACLASS_TYPE_CASES
    )
    supported_field_names = tuple(
        case.field_name for case in SUPPORTED_DATACLASS_TYPE_CASES
    )

    assert pt_field_names == supported_field_names
    assert len(pt_field_names) == len(set(pt_field_names))


def test_pt_supported_type_outputs_cover_registry() -> None:
    """pydantic_to outputs must cover every SupportedTypeCase field_name."""
    pt_field_names = tuple(case.field_name for case in PT_SUPPORTED_TYPE_CASES)
    supported_field_names = tuple(case.field_name for case in SUPPORTED_TYPE_CASES)

    assert pt_field_names == supported_field_names
    assert len(pt_field_names) == len(set(pt_field_names))


@pytest.mark.parametrize(
    "type_hint",
    (
        Fraction,
        PtCustomFraction,
        Fraction | None,
        Annotated[PtCustomFraction | None, "metadata"],
    ),
)
def test_from_python_type_fraction(type_hint: TypeForm[object]) -> None:
    """Fraction subclasses and wrappers should retain their independent conversion category."""
    assert PtType.from_python_type(type_hint) is PtType.FRACTION
