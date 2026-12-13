"""Internal DTOs for pydantic_to schema generation."""

from __future__ import annotations

import sys
from collections.abc import Collection
from enum import Enum
from typing import Annotated, cast, get_origin

from pydantic import Field, GetPydanticSchema
from typing_slop import get_python_type, get_type_hint, is_python_type

from pydantic_to.dtos.dtos_base import _FrozenPydanticModelBase

if sys.version_info >= (
    3,
    15,
):  # pragma: no cover - Python version guard; avoid skewing coverage across versions
    from typing import TypeForm
else:  # pragma: no cover - Python version guard; avoid skewing coverage across versions
    from typing_extensions import TypeForm


class PtType(Enum):
    """Core Python/Pydantic types normalized for schema conversion."""

    ANY = "any"
    """Open / unconstrained value (`typing.Any`)."""

    BOOL = "bool"
    """Boolean value."""

    BYTES = "bytes"
    """Binary / bytes value."""

    CALLABLE = "callable"
    """Callable / function value."""

    COMPLEX = "complex"
    """Complex number."""

    CUSTOM_OBJECT = "custom_object"
    """Arbitrary user-defined object without a more specific PtType."""

    DATACLASS = "dataclass"
    """Python dataclass instance/type."""

    DATE = "date"
    """Calendar date without time of day."""

    DATETIME = "datetime"
    """Date and time."""

    DECIMAL = "decimal"
    """Decimal number (`decimal.Decimal`)."""

    DICT = "dict"
    """Mapping / dict container."""

    ENUM = "enum"
    """Enum type or enum member set."""

    FLOAT = "float"
    """Floating-point number."""

    FRACTION = "fraction"
    """Rational number (`fractions.Fraction`)."""

    INT = "int"
    """Integer number."""

    IP = "ip"
    """IP address."""

    IP_RANGE = "ip_range"
    """IP network / range."""

    LIST = "list"
    """List-like sequence."""

    LITERAL = "literal"
    """Fixed literal value set (`typing.Literal`)."""

    NONE = "none"
    """Standalone `None`."""

    PYDANTIC_MODEL = "pydantic_model"
    """Pydantic model instance/type."""

    SET = "set"
    """Set or frozenset container."""

    STR = "str"
    """Ordinary string."""

    STR_SECRET = "str_secret"  # nosec B105 - type classifier, not a credential.
    """Secret / masked string value."""

    STR_SERIALIZED = "str_serialized"
    """Value that serializes as a string (path-like, etc.)."""

    TYPED_DICT = "typed_dict"
    """TypedDict instance/type."""

    URL = "url"
    """URL string / URL object."""

    @classmethod
    def from_python_type(cls, type_hint: TypeForm[object]) -> PtType:
        """Gets PyType for a Python type hint like `str | None`.

        Args:
            type_hint: A Python annotation, optionally wrapped or a union.

        Returns:
            The shared representation selected by from_python_types.

        Raises:
            NotImplementedError: If type_hint is unsupported.

        Examples:
            >>> PtType.from_python_type(int)
            <PtType.INT: 'int'>

            >>> PtType.from_python_type(str | None)
            <PtType.STR: 'str'>
        """
        return cls.from_python_types((type_hint,))

    @classmethod
    def from_python_types(cls, type_hints: Collection[TypeForm[object]]) -> PtType:  # noqa: PLR0911 - arguably more readable as one function
        """Choose one schema type for the possible types of a field.

        For example, int | str uses STR because str cannot always be safely stored as an int.

        Args:
            type_hints: One or more annotations, including unions and wrapped hints.

        Returns:
            The schema type used for all the input types.

        Raises:
            ValueError: If type_hints is empty.
            NotImplementedError: If an input type is unsupported.

        Examples:
            >>> PtType.from_python_types((bool, int))
            <PtType.INT: 'int'>

            >>> PtType.from_python_types((int, float))
            <PtType.FLOAT: 'float'>

            >>> PtType.from_python_types((int, str))
            <PtType.STR: 'str'>
        """
        if not type_hints:
            raise ValueError("At least one type hint is required.")

        # get unique type hints
        # e.g. de-dupe int and an alias for int
        unique_member_type_hints: list[TypeForm[object]] = []
        for type_hint in type_hints:
            for member_type_hint in get_type_hint.unwrap_type_hints(type_hint):
                if member_type_hint not in unique_member_type_hints:
                    unique_member_type_hints.append(member_type_hint)

        # filter None unless it is the only choice
        unique_member_type_hints = [
            member_type_hint
            for member_type_hint in unique_member_type_hints
            if member_type_hint is not None
            and not is_python_type.is_none_type(member_type_hint)
        ] or [type(None)]

        if len(unique_member_type_hints) == 1:
            # Most fields have just one type; classify it directly.
            return cls._from_unwrapped_type_hint(unique_member_type_hints[0])

        # collect possible types for enum members/literal values
        # otherwise, just call _from_unwrapped_type_hint on each member
        possible_pt_types = {
            cls._get_member_pt_type(member_type_hint)
            for member_type_hint in unique_member_type_hints
        }

        # start with the loosest possible type (ANY)
        if cls.ANY in possible_pt_types:
            return cls.ANY

        # Different lists or structured objects may have different contents. Store the whole object without indexing its contents.
        if possible_pt_types.intersection(
            {
                cls.CUSTOM_OBJECT,
                cls.DATACLASS,
                cls.DICT,
                cls.LIST,
                cls.PYDANTIC_MODEL,
                cls.SET,
                cls.TYPED_DICT,
            }
        ):
            return cls.CUSTOM_OBJECT

        if len(possible_pt_types) == 1:
            # For example, two integer enums can both use INT.
            return next(iter(possible_pt_types))

        # FLOAT preserves decimal places in int | float. INT can also hold bool values.
        if possible_pt_types.issubset({cls.BOOL, cls.FLOAT, cls.INT}):
            return cls.FLOAT if cls.FLOAT in possible_pt_types else cls.INT

        # Use DATETIME for date | datetime so the time of day is not lost.
        if possible_pt_types.issubset({cls.DATE, cls.DATETIME}):
            return cls.DATETIME

        if cls.CALLABLE in possible_pt_types:
            # A function cannot use a number or string field. Use the general object type.
            return cls.CUSTOM_OBJECT

        # Mixing scalar types such as int | str uses strings. Keep secret values masked.
        return cls.STR_SECRET if cls.STR_SECRET in possible_pt_types else cls.STR

    def is_expandable_object(self) -> bool:
        """Return True for nested Pydantic model, dataclass, or TypedDict object containers.

        Used by constants generators to skip emitting a parent container's own field path
        (e.g. 'address') when its nested child fields (e.g. 'address.city') are already emitted.

        Returns:
            True when self is PtType.DATACLASS, PtType.PYDANTIC_MODEL, or PtType.TYPED_DICT; otherwise False.

        Examples:
            >>> PtType.PYDANTIC_MODEL.is_expandable_object()
            True

            >>> PtType.STR.is_expandable_object()
            False
        """
        return self in {PtType.DATACLASS, PtType.PYDANTIC_MODEL, PtType.TYPED_DICT}

    @classmethod
    def _from_unwrapped_type_hint(cls, unwrapped_type_hint: TypeForm[object]) -> PtType:  # noqa: PLR0912, PLR0911 - arguably more readable as one function
        """Classify one unwrapped annotation, preserving specialized scalar types."""
        if is_python_type.is_any_type(unwrapped_type_hint):
            return cls.ANY

        if is_python_type.is_none_type(unwrapped_type_hint):
            return cls.NONE

        if is_python_type.is_bool_type(unwrapped_type_hint):
            return cls.BOOL

        # check secrets before bytes/str so their masking rules take priority
        if is_python_type.is_secret_type(unwrapped_type_hint):
            return cls.STR_SECRET

        # check enums before scalar types: an enum can also subclass int, str, or date
        if is_python_type.is_enum_type(unwrapped_type_hint):
            return cls.ENUM

        if is_python_type.is_bytes_type(unwrapped_type_hint):
            return cls.BYTES

        if is_python_type.is_callable_type(unwrapped_type_hint):
            return cls.CALLABLE

        if is_python_type.is_complex_type(unwrapped_type_hint):
            return cls.COMPLEX

        # datetime subclasses date; check it first so the time of day is not lost
        # is_date_type does return False for datetime currently but that could change
        if is_python_type.is_datetime_type(unwrapped_type_hint):
            return cls.DATETIME

        if is_python_type.is_date_type(unwrapped_type_hint):
            return cls.DATE

        if is_python_type.is_fraction_type(unwrapped_type_hint):
            return cls.FRACTION

        if is_python_type.is_decimal_like_type(unwrapped_type_hint):
            return cls.DECIMAL

        if is_python_type.is_mapping_type(unwrapped_type_hint):
            return cls.DICT

        if is_python_type.is_float_type(unwrapped_type_hint):
            return cls.FLOAT

        if is_python_type.is_int_type(unwrapped_type_hint):
            return cls.INT

        if is_python_type.is_ip_address_type(unwrapped_type_hint):
            return cls.IP

        if is_python_type.is_ip_network_type(unwrapped_type_hint):
            return cls.IP_RANGE

        if is_python_type.is_list_like_type(unwrapped_type_hint):
            return cls.LIST

        # Literal before path/str: treat fixed literal sets like enum/str for schemas.
        if is_python_type.is_literal_type(unwrapped_type_hint):
            return cls.LITERAL

        if is_python_type.is_path_type(unwrapped_type_hint):
            return cls.STR

        if is_python_type.is_set_type(
            unwrapped_type_hint
        ) or is_python_type.is_frozenset_type(unwrapped_type_hint):
            return cls.SET

        if is_python_type.is_serialized_str_type(unwrapped_type_hint):
            return cls.STR_SERIALIZED

        if is_python_type.is_str_type(unwrapped_type_hint):
            return cls.STR

        if is_python_type.is_url_type(unwrapped_type_hint):
            return cls.URL

        if is_python_type.is_pydantic_model_type(unwrapped_type_hint):
            return cls.PYDANTIC_MODEL

        if is_python_type.is_dataclass_type(unwrapped_type_hint):
            return cls.DATACLASS

        if is_python_type.is_typed_dict_type(unwrapped_type_hint):
            return cls.TYPED_DICT

        if is_python_type.is_type_var_type(unwrapped_type_hint):
            return cls.CUSTOM_OBJECT

        # Remaining user-defined classes and generics (CustomClass, CustomGeneric[T],
        # Union[int, float], tuple[str, int], type[str], Secret[str], ...).
        # Check these last so a structured object above is not mistaken for an arbitrary object.
        origin = get_origin(unwrapped_type_hint)
        if isinstance(unwrapped_type_hint, type) or origin is not None:
            return cls.CUSTOM_OBJECT

        raise NotImplementedError(f"Unexpected Python type: {unwrapped_type_hint}")

    @classmethod
    def _get_member_pt_type(cls, type_hint: TypeForm[object]) -> PtType:
        """Use enum and literal value types when combining multiple union members."""
        if is_python_type.is_enum_type(type_hint):
            type_hint = get_python_type.get_enum_value_type(
                cast("type[Enum]", type_hint)
            )
        elif is_python_type.is_literal_type(type_hint):
            type_hint = get_python_type.get_literal_value_type(type_hint)

        return cls._from_unwrapped_type_hint(type_hint)


class PtTraversedField(_FrozenPydanticModelBase):
    """One field discovered while walking a Pydantic model, dataclass, or TypedDict."""

    field_name: str = Field(
        description="Immediate attribute name declared on model_name.",
        examples=["city", "id"],
    )
    field_path: str = Field(
        description="Dotted path from root_model_name down to this field.",
        examples=["address.city", "id"],
    )
    model_name: str = Field(
        description="Class name of the model that directly declares this field.",
        examples=["Address", "User"],
    )
    nested_model_name: str | None = Field(
        description="Class name of the single nested model for model or list[Model] fields, or None.",
        examples=["Address", None],
    )
    optional: bool = Field(
        description="Whether the field can be omitted or None in generated schemas.",
        examples=[True, False],
    )
    pt_type: PtType = Field(
        description="Normalized schema type category for this field.",
        examples=[PtType.STR, PtType.INT],
    )
    root_model_name: str = Field(
        description="Top-level entry class name from config.models that traversal started from.",
        examples=["User"],
    )
    # Type forms describe annotations; use object validation when storing this reflection metadata.
    type_hint: Annotated[
        TypeForm[object],
        GetPydanticSchema(lambda _source_type, handler: handler(object)),
    ] = Field(
        description="Resolved Python type annotation for this field.",
        examples=["str", "str | None"],
    )
