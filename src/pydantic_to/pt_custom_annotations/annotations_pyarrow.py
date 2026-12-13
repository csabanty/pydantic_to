"""PyArrow Annotated metadata markers for pydantic_to."""

from __future__ import annotations

import sys
from abc import ABC
from collections.abc import Collection

from pydantic_to.pt_config.pt_config import PtOutputType
from pydantic_to.pt_custom_annotations.base_type_annotation import (
    BaseCustomTypeAnnotation,
)

if sys.version_info >= (
    3,
    15,
):  # pragma: no cover - Python version guard; avoid skewing coverage across versions
    from typing import TypeForm
else:  # pragma: no cover - Python version guard; avoid skewing coverage across versions
    from typing_extensions import TypeForm


class PtCustomPyArrowAnnotation(BaseCustomTypeAnnotation, ABC):
    """Abstract base class to define a PyArrow field annotation.

    Subclass this to replace a field's base PyArrow type or modify the converted type.
    """

    output_type = PtOutputType.PYARROW
    """Target output format for PyArrow annotations (`PtOutputType.PYARROW`)."""

    @classmethod
    def get_new_default_type(cls, type_hint: TypeForm[object]) -> str | None:
        """Return a replacement PyArrow type, or None to use the default type.

        Runs before default type conversion to supply the field's base PyArrow type
        (e.g. pa.large_string() instead of pa.string()).

        modify_type then runs to potentially modify it.

        Only one annotation can supply a new default type. For stacking use modify_type.

        Args:
            type_hint: The field type hint being converted, e.g. list[int].

        Returns:
            Replacement type expression, or None to use the default type.

        Examples:
            >>> from pydantic_to.pt_custom_annotations import PtPyArrowDictionaryField

            >>> PtPyArrowDictionaryField.get_new_default_type(list[int]) is None
            True
        """
        return None

    @classmethod
    def modify_type(cls, type_hint: TypeForm[object], pyarrow_type: str) -> str:
        """Return pyarrow_type after applying this annotation's optional modification.

        Runs after the base type is chosen (either from get_new_default_type or default conversion)
        to wrap or transform it (e.g. pa.dictionary(...)).

        Multiple annotations can implement modify_type and stack in annotation order.

        Args:
            type_hint: The field type hint that produced pyarrow_type.
            pyarrow_type: Base PyArrow type produced before applying this annotation.

        Returns:
            Modified PyArrow type expression.

        Examples:
            >>> from pydantic_to.pt_custom_annotations import PtPyArrowStringField

            >>> PtPyArrowStringField.modify_type(str, "pa.string()")
            'pa.string()'
        """
        return pyarrow_type


class PtPyArrowStringField(PtCustomPyArrowAnnotation):
    """Store a string as an Arrow UTF-8 string.

    Type produced:
        pa.string()

    Example:
        - Before (with a large-string default): pa.large_string()
        - After: pa.string()
    """

    python_type = str
    """Accepted Python field base type."""

    @classmethod
    def get_new_default_type(cls, type_hint: TypeForm[object]) -> str:
        """Return the explicit Arrow type expression."""
        return "pa.string()"


class PtPyArrowLargeStringField(PtCustomPyArrowAnnotation):
    """Use 64-bit offsets for an Arrow UTF-8 string.

    Type produced:
        pa.large_string()

    Example:
        - Before: pa.string()
        - After: pa.large_string()
    """

    python_type = str
    """Accepted Python field base type."""

    @classmethod
    def get_new_default_type(cls, type_hint: TypeForm[object]) -> str:
        """Return the explicit Arrow type expression."""
        return "pa.large_string()"


class PtPyArrowBinaryField(PtCustomPyArrowAnnotation):
    """Store bytes as Arrow binary values.

    Type produced:
        pa.binary()

    Example:
        - Before (with a large-binary default): pa.large_binary()
        - After: pa.binary()
    """

    python_type = bytes
    """Accepted Python field base type."""

    @classmethod
    def get_new_default_type(cls, type_hint: TypeForm[object]) -> str:
        """Return the explicit Arrow type expression."""
        return "pa.binary()"


class PtPyArrowDictionaryField(PtCustomPyArrowAnnotation):
    """Dictionary-encode a string field using signed 32-bit dictionary indices.

    Type produced (wrapped around the field's base type):
        pa.dictionary(pa.int32(), ...)

    Example:
        - Before: pa.string()
        - After: pa.dictionary(pa.int32(), pa.string())
    """

    python_type = str
    """Accepted Python field base type (`str`)."""

    @classmethod
    def modify_type(cls, type_hint: TypeForm[object], pyarrow_type: str) -> str:
        """Wrap the inferred or replacement string type in a dictionary type."""
        return f"pa.dictionary(pa.int32(), {pyarrow_type})"


class PtPyArrowLargeListField(PtCustomPyArrowAnnotation):
    """Use 64-bit list offsets while retaining element types and nullability.

    Type produced (with the field's existing element type):
        pa.large_list(...)

    Example:
        - Before: pa.list_(pa.field("item", pa.string(), nullable=False))
        - After: pa.large_list(pa.field("item", pa.string(), nullable=False))
    """

    python_type = Collection
    """Accepted Python field base type (`Collection`)."""

    @classmethod
    def modify_type(cls, type_hint: TypeForm[object], pyarrow_type: str) -> str:
        """Replace an Arrow list factory, rejecting incompatible replacements."""
        if pyarrow_type.startswith("pa.large_list("):
            return pyarrow_type
        if not pyarrow_type.startswith("pa.list_("):
            raise ValueError(
                f"{cls.__name__} requires an Arrow list type, got {pyarrow_type!r}"
            )
        return "pa.large_list(" + pyarrow_type[len("pa.list_(") :]
