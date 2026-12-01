"""Tests for pydantic_to.dtos.internal_dtos."""

from __future__ import annotations

import pytest

from pydantic_to.dtos.internal_dtos import PtType
from pydantic_to_fixtures.pt_supported_type_cases import (
    PT_SUPPORTED_DATACLASS_TYPE_CASES,
    PT_SUPPORTED_TYPE_CASES,
    PtSupportedTypeCase,
)
from typing_utils_fixtures.supported_type_cases import (
    SUPPORTED_DATACLASS_TYPE_CASES,
    SUPPORTED_TYPE_CASES,
)


@pytest.mark.parametrize(
    "case",
    PT_SUPPORTED_TYPE_CASES,
    ids=[case.field_name for case in PT_SUPPORTED_TYPE_CASES],
)
def test_from_python_type(case: PtSupportedTypeCase) -> None:
    """from_python_type should map each SupportedTypeCase python_type to its PtType."""
    assert PtType.from_python_type(case.python_type) is case.pt_type


@pytest.mark.parametrize(
    "case",
    PT_SUPPORTED_DATACLASS_TYPE_CASES,
    ids=[case.field_name for case in PT_SUPPORTED_DATACLASS_TYPE_CASES],
)
def test_from_python_type_dataclass_registry(case: PtSupportedTypeCase) -> None:
    """from_python_type should map each SupportedTypesDataclass field type to its PtType."""
    assert PtType.from_python_type(case.python_type) is case.pt_type


def test_from_python_type_covers_all_pt_types() -> None:
    """from_python_type registry cases should exercise every PtType value."""
    covered_pt_types = {case.pt_type for case in PT_SUPPORTED_TYPE_CASES}

    assert covered_pt_types == set(PtType)


def test_from_python_type_unexpected() -> None:
    """from_python_type should raise for non-type objects that are not schema primitives."""
    with pytest.raises(NotImplementedError, match=r"Unexpected Python type: Ellipsis"):
        PtType.from_python_type(...)


@pytest.mark.parametrize(
    ("pt_type", "expected"),
    [
        (PtType.ANY, False),
        (PtType.CUSTOM_OBJECT, False),
        (PtType.DATACLASS, True),
        (PtType.LIST, False),
        (PtType.PYDANTIC_MODEL, True),
        (PtType.STR, False),
    ],
)
def test_is_expandable_object(pt_type: PtType, expected: bool) -> None:
    """is_expandable_object should be True only for nested BaseModel/dataclass containers."""
    assert pt_type.is_expandable_object() is expected


def test_pt_supported_type_outputs_cover_registry() -> None:
    """pydantic_to outputs must cover every typing_utils SupportedTypeCase field_name."""
    pt_field_names = tuple(case.field_name for case in PT_SUPPORTED_TYPE_CASES)
    supported_field_names = tuple(case.field_name for case in SUPPORTED_TYPE_CASES)

    assert pt_field_names == supported_field_names
    assert len(pt_field_names) == len(set(pt_field_names))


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
