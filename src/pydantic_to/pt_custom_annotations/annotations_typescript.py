"""TypeScript Annotated metadata markers for pydantic_to."""

from __future__ import annotations

import sys
from abc import ABC
from datetime import date
from numbers import Number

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


class PtCustomTypeScriptAnnotation(BaseCustomTypeAnnotation, ABC):
    """Abstract base class to define a TypeScript field annotation.

    Subclass this to replace a field's base TypeScript type or modify the converted type.
    """

    output_type = PtOutputType.TYPESCRIPT
    """Target output format for TypeScript annotations (`PtOutputType.TYPESCRIPT`)."""

    @classmethod
    def get_new_default_type(cls, type_hint: TypeForm[object]) -> str | None:
        """Return a replacement TypeScript type, or None to use the default type.

        Runs before default type conversion to supply the field's base TypeScript type
        (e.g. Date instead of string).

        modify_type then runs to potentially modify it.

        Only one annotation can supply a new default type. For stacking use modify_type.

        Args:
            type_hint: The field type hint being converted, e.g. list[int].

        Returns:
            Replacement type expression, or None to use the default type.

        Examples:
            >>> from pydantic_to.pt_custom_annotations import PtTypescriptReadonlyField

            >>> PtTypescriptReadonlyField.get_new_default_type(list[int]) is None
            True
        """
        return None

    @classmethod
    def modify_type(cls, type_hint: TypeForm[object], typescript_type: str) -> str:
        """Return typescript_type after applying this annotation's optional modification.

        Runs after the base type is chosen (either from get_new_default_type or default conversion)
        to wrap or transform it (e.g. Readonly<...>).

        Multiple annotations can implement modify_type and stack in annotation order.

        Args:
            type_hint: The field type hint that produced typescript_type.
            typescript_type: Base TypeScript type produced before applying this annotation.

        Returns:
            Modified TypeScript type expression.

        Examples:
            >>> from pydantic_to.pt_custom_annotations import PtTypescriptDateField

            >>> PtTypescriptDateField.modify_type(date, "Date")
            'Date'
        """
        return typescript_type


class PtTypescriptDateField(PtCustomTypeScriptAnnotation):
    """Mark a date or datetime field as TypeScript Date.

    Type produced:
        Date

    Example:
        - Before: string
        - After: Date

    JSON dates are strings; use this when consumers convert those strings to Date objects.
    """

    python_type = date
    """Accepted Python field base type (`date` / `datetime`)."""

    @classmethod
    def get_new_default_type(cls, type_hint: TypeForm[object]) -> str:
        """Return the TypeScript Date type.

        Args:
            type_hint: The date or datetime field type hint being converted.

        Returns:
            TypeScript Date type expression.

        Examples:
            >>> from pydantic_to.pt_custom_annotations import PtTypescriptDateField

            >>> PtTypescriptDateField.get_new_default_type(date)
            'Date'
        """
        return "Date"


class PtTypescriptNumberField(PtCustomTypeScriptAnnotation):
    """Mark a numeric field as TypeScript number.

    Type produced:
        number

    Example:
        - Before (for Decimal or Fraction): string
        - After: number

    Use this for Decimal or Fraction fields whose serialized values are converted to numbers.
    """

    python_type = Number
    """Accepted Python field base type (`numbers.Number`)."""

    @classmethod
    def get_new_default_type(cls, type_hint: TypeForm[object]) -> str:
        """Return the TypeScript number type.

        Args:
            type_hint: The numeric field type hint being converted, e.g. Decimal.

        Returns:
            TypeScript number type expression.

        Examples:
            >>> from decimal import Decimal
            >>> from pydantic_to.pt_custom_annotations import PtTypescriptNumberField

            >>> PtTypescriptNumberField.get_new_default_type(Decimal)
            'number'
        """
        return "number"


class PtTypescriptReadonlyField(PtCustomTypeScriptAnnotation):
    """Wrap a field's generated type in TypeScript Readonly.

    Type produced (wrapped around the field's base type):
        Readonly<...>

    Example:
        - Before: number[]
        - After: Readonly<number[]>

    Readonly prevents assignment to immediate properties; nested values remain mutable.
    """

    python_type = None
    """Accepted Python field base type, or None to accept any type."""

    @classmethod
    def modify_type(cls, type_hint: TypeForm[object], typescript_type: str) -> str:
        """Wrap typescript_type in Readonly without changing its element conversion.

        Args:
            type_hint: The field type hint that produced typescript_type, e.g. list[int].
            typescript_type: Base TypeScript type produced before applying this annotation.

        Returns:
            TypeScript Readonly type expression.

        Examples:
            >>> from pydantic_to.pt_custom_annotations import PtTypescriptReadonlyField

            >>> PtTypescriptReadonlyField.modify_type(list[int], "number[]")
            'Readonly<number[]>'
        """
        return f"Readonly<{typescript_type}>"
