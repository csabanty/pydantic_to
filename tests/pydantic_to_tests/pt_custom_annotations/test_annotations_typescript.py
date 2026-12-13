"""Tests for pydantic_to.pt_custom_annotations.annotations_typescript."""

from __future__ import annotations

import inspect
from datetime import date, datetime
from decimal import Decimal
from fractions import Fraction
from typing import Annotated, Any, cast

import pytest

from pydantic_to.pt_config.pt_config import PtOutputType
from pydantic_to.pt_custom_annotations import (
    PtCustomTypeScriptAnnotation,
    PtTypescriptDateField,
    PtTypescriptNumberField,
    PtTypescriptReadonlyField,
)
from pydantic_to.pt_custom_annotations import (
    annotations_typescript as annotations_typescript_mod,
)


class _ConcreteTypescriptAnnotation(PtCustomTypeScriptAnnotation):
    """Minimal concrete TypeScript annotation for base-class default coverage."""

    python_type = None


def test_pt_typescript_annotation_is_abstract() -> None:
    """PtCustomTypeScriptAnnotation should stay abstract until python_type is set."""
    assert inspect.isabstract(PtCustomTypeScriptAnnotation) is True
    assert inspect.isabstract(_ConcreteTypescriptAnnotation) is False
    assert _ConcreteTypescriptAnnotation.output_type is PtOutputType.TYPESCRIPT


def test_pt_typescript_annotation_get_new_default_type() -> None:
    """get_new_default_type should default to None so normal conversion wins."""
    assert _ConcreteTypescriptAnnotation.get_new_default_type(str) is None


def test_pt_typescript_annotation_modify_type() -> None:
    """modify_type should preserve the converted TypeScript type."""
    assert _ConcreteTypescriptAnnotation.modify_type(str, "string") == "string"


@pytest.mark.parametrize("type_hint", (date, datetime))
def test_pt_typescript_date_field_get_new_default_type(type_hint: type) -> None:
    """get_new_default_type should use Date for compatible Python date fields."""
    assert PtTypescriptDateField.get_new_default_type(type_hint) == "Date"
    assert PtTypescriptDateField.validate_type_hint(type_hint) is None
    assert PtCustomTypeScriptAnnotation.get_valid_custom_annotations(
        cast("Any", Annotated[type_hint, PtTypescriptDateField])
    ) == (PtTypescriptDateField,)


@pytest.mark.parametrize("type_hint", (int, float, complex, Decimal, Fraction))
def test_pt_typescript_number_field_get_new_default_type(type_hint: type) -> None:
    """get_new_default_type should use number for compatible Python numeric fields."""
    assert PtTypescriptNumberField.get_new_default_type(type_hint) == "number"
    assert PtTypescriptNumberField.validate_type_hint(type_hint) is None


@pytest.mark.parametrize(
    ("annotation", "type_hint", "required"),
    (
        (PtTypescriptDateField, str, "date"),
        (PtTypescriptNumberField, str, "Number"),
    ),
)
def test_pt_typescript_annotation_validate_type_hint(
    annotation: type[PtCustomTypeScriptAnnotation], type_hint: type, required: str
) -> None:
    """validate_type_hint should reject annotations on incompatible Python fields."""
    with pytest.raises(
        TypeError, match=f"{annotation.__name__} requires a {required} field"
    ):
        annotation.validate_type_hint(type_hint)


@pytest.mark.parametrize("type_hint", (Any, int, list[str], dict[str, int]))
def test_pt_typescript_readonly_field_validate_type_hint(
    type_hint: Any,
) -> None:
    """Readonly should accept every Python type."""
    assert PtTypescriptReadonlyField.python_type is None
    assert PtTypescriptReadonlyField.validate_type_hint(type_hint) is None


@pytest.mark.parametrize(
    "typescript_type",
    ("string", "number[]", "Record<string, number>", "First | Second"),
)
def test_pt_typescript_readonly_field_modify_type(
    typescript_type: str,
) -> None:
    """modify_type should wrap the complete converted type in Readonly."""
    assert (
        PtTypescriptReadonlyField.modify_type(str, typescript_type)
        == f"Readonly<{typescript_type}>"
    )


def test_annotations_typescript_module_exports() -> None:
    """Public TypeScript annotation classes should remain exported from the package module."""
    assert (
        annotations_typescript_mod.PtCustomTypeScriptAnnotation
        is PtCustomTypeScriptAnnotation
    )
    assert annotations_typescript_mod.PtTypescriptDateField is PtTypescriptDateField
    assert annotations_typescript_mod.PtTypescriptNumberField is PtTypescriptNumberField
    assert (
        annotations_typescript_mod.PtTypescriptReadonlyField
        is PtTypescriptReadonlyField
    )
