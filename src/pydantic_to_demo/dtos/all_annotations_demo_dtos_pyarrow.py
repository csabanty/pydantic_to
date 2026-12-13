"""Demo DTOs demonstrating all built-in and custom PyArrow annotations."""

from __future__ import annotations

import sys
from typing import Annotated

from pydantic import BaseModel, ConfigDict

if sys.version_info >= (
    3,
    15,
):  # pragma: no cover - Python version guard; avoid skewing coverage across versions
    from typing import TypeForm
else:  # pragma: no cover - Python version guard; avoid skewing coverage across versions
    from typing_extensions import TypeForm

from pydantic_to.pt_custom_annotations import (
    PtCustomPyArrowAnnotation,
    PtPyArrowBinaryField,
    PtPyArrowDictionaryField,
    PtPyArrowLargeListField,
    PtPyArrowLargeStringField,
    PtPyArrowStringField,
)


class CustomFixedBinaryPyArrowAnnotation(PtCustomPyArrowAnnotation):
    """Custom PyArrow annotation demonstrating replacement and modification hooks."""

    python_type = bytes

    @classmethod
    def get_new_default_type(cls, type_hint: TypeForm[object]) -> str:
        """Return a fixed-width binary type for identifiers."""
        return "pa.binary(16)"

    @classmethod
    def modify_type(cls, type_hint: TypeForm[object], pyarrow_type: str) -> str:
        """Dictionary encode the generated identifier type."""
        return f"pa.dictionary(pa.int32(), {pyarrow_type})"


class SerializedRecursivePyArrowAnnotation(PtCustomPyArrowAnnotation):
    """Represent recursive links as strings; callers serialize values before storing them."""

    python_type = None

    @classmethod
    def get_new_default_type(cls, type_hint: TypeForm[object]) -> str:
        """Use a string because Arrow cannot represent recursive structs."""
        return "pa.string()"


class AllAnnotationsPyArrowDemoModel(BaseModel):
    """Pydantic model exercising every built-in PyArrow annotation and stacking."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    binary_value: Annotated[bytes, PtPyArrowBinaryField]
    custom_identifier: Annotated[bytes, CustomFixedBinaryPyArrowAnnotation]
    dictionary_label: Annotated[str, PtPyArrowDictionaryField]
    large_labels: Annotated[list[str], PtPyArrowLargeListField]
    large_text: Annotated[str, PtPyArrowLargeStringField]
    nested_large_text: list[Annotated[str, PtPyArrowLargeStringField]]
    stacked_dictionary_text: Annotated[
        str,
        PtPyArrowLargeStringField,
        PtPyArrowDictionaryField,
    ]
    string_value: Annotated[str, PtPyArrowStringField]
