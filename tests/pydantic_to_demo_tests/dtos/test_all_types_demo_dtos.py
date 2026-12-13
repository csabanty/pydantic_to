"""Lockstep tests for pydantic_to_demo.dtos.all_types_demo_dtos against supported_type_cases."""

from __future__ import annotations

from dataclasses import fields as dataclass_fields

from pydantic_to_demo.dtos.all_types_demo_dtos_dataclass import AllTypesDemoDataclass
from pydantic_to_demo.dtos.all_types_demo_dtos_pydantic import (
    AllTypesDemoModel,
    AllTypesDemoModelArbitrary,
)
from pydantic_to_demo.dtos.all_types_demo_dtos_typedict import AllTypesDemoTypedDict
from pydantic_to_fixtures.supported_type_cases import (
    SUPPORTED_ARBITRARY_TYPE_CASES,
    SUPPORTED_DATACLASS_TYPE_CASES,
    SUPPORTED_STANDARD_TYPE_CASES,
)


def test_all_types_demo_dataclass_matches_supported_dataclass_type_cases() -> None:
    """AllTypesDemoDataclass fields stay in lockstep with SUPPORTED_DATACLASS_TYPE_CASES."""
    actual_fields = tuple(f.name for f in dataclass_fields(AllTypesDemoDataclass))
    expected_fields = tuple(case.field_name for case in SUPPORTED_DATACLASS_TYPE_CASES)
    assert actual_fields == expected_fields


def test_all_types_demo_model_arbitrary_matches_supported_arbitrary_type_cases() -> (
    None
):
    """AllTypesDemoModelArbitrary fields stay in lockstep with SUPPORTED_ARBITRARY_TYPE_CASES."""
    actual_fields = tuple(AllTypesDemoModelArbitrary.model_fields)
    expected_fields = tuple(case.field_name for case in SUPPORTED_ARBITRARY_TYPE_CASES)
    assert actual_fields == expected_fields


def test_all_types_demo_model_matches_supported_standard_type_cases() -> None:
    """AllTypesDemoModel fields stay in lockstep with SUPPORTED_STANDARD_TYPE_CASES."""
    actual_fields = tuple(
        sorted(
            set(AllTypesDemoModel.model_fields).union(
                AllTypesDemoModel.model_computed_fields
            )
        )
    )
    expected_fields = tuple(case.field_name for case in SUPPORTED_STANDARD_TYPE_CASES)
    assert actual_fields == expected_fields


def test_all_types_demo_typed_dict_matches_supported_dataclass_type_cases() -> None:
    """AllTypesDemoTypedDict keys stay in lockstep with SUPPORTED_DATACLASS_TYPE_CASES."""
    actual_fields = tuple(AllTypesDemoTypedDict.__annotations__)
    expected_fields = tuple(case.field_name for case in SUPPORTED_DATACLASS_TYPE_CASES)
    assert actual_fields == expected_fields
