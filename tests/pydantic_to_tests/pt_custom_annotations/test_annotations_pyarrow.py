"""Tests for PyArrow annotation hooks and marker validation."""

from __future__ import annotations

import sys
from typing import Annotated

import pytest

if sys.version_info >= (3, 15):
    from typing import TypeForm
else:
    from typing_extensions import TypeForm

from pydantic_to.pt_config import PtOutputType
from pydantic_to.pt_custom_annotations import (
    PtCustomPyArrowAnnotation,
    PtPyArrowBinaryField,
    PtPyArrowDictionaryField,
    PtPyArrowLargeListField,
    PtPyArrowLargeStringField,
    PtPyArrowStringField,
)


def test_pyarrow_base_annotation_hooks() -> None:
    """Default annotation hooks preserve the inferred type expression."""
    assert PtCustomPyArrowAnnotation.output_type is PtOutputType.PYARROW
    assert PtPyArrowDictionaryField.get_new_default_type(str) is None
    assert PtPyArrowStringField.modify_type(str, "pa.string()") == "pa.string()"


@pytest.mark.parametrize(
    ("marker", "type_hint", "expected"),
    (
        (PtPyArrowBinaryField, bytes, "pa.binary()"),
        (PtPyArrowStringField, str, "pa.string()"),
        (PtPyArrowLargeStringField, str, "pa.large_string()"),
    ),
)
def test_pyarrow_replacement_annotations(
    marker: type[PtCustomPyArrowAnnotation], type_hint: TypeForm[object], expected: str
) -> None:
    """Expose explicit replacements and validate accepted base types."""
    marker.validate_type_hint(type_hint)
    assert marker.get_new_default_type(type_hint) == expected


@pytest.mark.parametrize(
    "marker",
    (
        PtPyArrowStringField,
        PtPyArrowLargeStringField,
        PtPyArrowDictionaryField,
        PtPyArrowBinaryField,
        PtPyArrowLargeListField,
    ),
)
def test_pyarrow_annotation_rejects_wrong_type(
    marker: type[PtCustomPyArrowAnnotation],
) -> None:
    """Reject annotations attached to incompatible integers."""
    with pytest.raises(TypeError, match="requires a"):
        marker.validate_type_hint(int)


def test_dictionary_modifier() -> None:
    """Stack dictionary encoding around the selected string storage type."""
    assert (
        PtPyArrowDictionaryField.modify_type(str, "pa.large_string()")
        == "pa.dictionary(pa.int32(), pa.large_string())"
    )


def test_large_list_modifier() -> None:
    """Keep nested element expressions and avoid double wrapping large lists."""
    assert (
        PtPyArrowLargeListField.modify_type(list[int], "pa.list_(pa.int64())")
        == "pa.large_list(pa.int64())"
    )
    assert (
        PtPyArrowLargeListField.modify_type(list[int], "pa.large_list(pa.int64())")
        == "pa.large_list(pa.int64())"
    )
    with pytest.raises(ValueError, match="requires an Arrow list type"):
        PtPyArrowLargeListField.modify_type(list[int], "pa.string()")


def test_nested_marker_discovery() -> None:
    """Find and validate annotations at their own collection depth."""
    hint = list[Annotated[str, PtPyArrowDictionaryField]]
    assert PtCustomPyArrowAnnotation.get_valid_custom_annotations(hint) == (
        PtPyArrowDictionaryField,
    )
    assert (
        PtCustomPyArrowAnnotation.get_valid_custom_annotations(hint, recursive=False)
        == ()
    )
