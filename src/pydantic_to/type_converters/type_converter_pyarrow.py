"""Convert PtType values into PyArrow type expressions."""

from __future__ import annotations

import sys
from datetime import time, timedelta
from enum import Enum
from types import UnionType
from typing import Annotated, Union, cast, get_args, get_origin

from typing_slop import get_python_type, get_type_hint, is_type_hint, types

from pydantic_to.pt_config.pt_config import PtFileConfig
from pydantic_to.pt_custom_annotations.annotations_pyarrow import (
    PtCustomPyArrowAnnotation,
)
from pydantic_to.type_converters.base_type_converter import BaseTypeConverter
from pydantic_to.utils.naming_utils import (
    camel_to_screaming_snake,
    format_python_model_name,
)

if sys.version_info >= (
    3,
    15,
):  # pragma: no cover - Python version guard; avoid skewing coverage across versions
    from typing import TypeForm
else:  # pragma: no cover - Python version guard; avoid skewing coverage across versions
    from typing_extensions import TypeForm


class TypeConverterPyArrow(BaseTypeConverter[str]):
    """PyArrow converter with configurable defaults and annotation hooks."""

    def convert_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Convert a type hint into a PyArrow type, applying PyArrow annotations.

        Args:
            type_hint: Python type annotation to convert, e.g. list[str] or int | None.
            config: File configuration supplying default PyArrow types.

        Returns:
            PyArrow type expression using the pa import alias.

        Raises:
            ValueError: If multiple annotations replace the field type, a map key is
                nullable, or a union has more than 128 distinct member types.
            TypeError: If an attached PyArrow annotation is incompatible with the field type.

        Examples:
            >>> from typing import Annotated
            >>> from pydantic import BaseModel
            >>> from pydantic_to.pt_config.pt_config import PtFileConfig
            >>> from pydantic_to.pt_custom_annotations import PtPyArrowLargeStringField

            >>> class User(BaseModel):
            ...     name: str

            >>> config = PtFileConfig(file_name="user", models=(User,))
            >>> converter = TypeConverterPyArrow()

            >>> converter.convert_type_hint(int, config)
            'pa.int64()'

            >>> converter.convert_type_hint(Annotated[str, PtPyArrowLargeStringField], config)
            'pa.large_string()'
        """
        pyarrow_annotations = self._get_outer_pyarrow_annotations(type_hint)
        return self._convert_annotated_type_hint(
            type_hint,
            config,
            annotations=tuple(
                (
                    annotation.__name__,
                    annotation.get_new_default_type(type_hint),
                    annotation.modify_type,
                )
                for annotation in pyarrow_annotations
            ),
            output_name="PyArrow",
            value_name="type",
        )

    def _get_outer_pyarrow_annotations(
        self, type_hint: TypeForm[object]
    ) -> tuple[type[PtCustomPyArrowAnnotation], ...]:
        """Validate all markers and return only those decorating the whole value.

        Union member markers must stay with their own member rather than modify
        every member's type. Aliases and requiredness wrappers do not affect scope.

        Examples:
            Annotated[str | None, PtPyArrowDictionaryField]
                -> (PtPyArrowDictionaryField,)
            Annotated[str, PtPyArrowDictionaryField] | int -> ()
            list[Annotated[str, PtPyArrowDictionaryField]] -> ()
        """
        outer_type_hint = get_type_hint.unwrap_type_hint_wrappers(
            type_hint, preserve_annotations=True
        )
        PtCustomPyArrowAnnotation.get_valid_custom_annotations(
            outer_type_hint, recursive=True
        )
        if get_origin(outer_type_hint) is not Annotated:
            return ()

        return tuple(
            metadata
            for metadata in get_args(outer_type_hint)[1:]
            if isinstance(metadata, type)
            and issubclass(metadata, PtCustomPyArrowAnnotation)
            and metadata.output_type is PtCustomPyArrowAnnotation.output_type
        )

    def _convert_unannotated_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Preserve union member types before normal PtType conversion.

        Examples:
            int | None -> 'pa.int64()'
            int | str -> "pa.dense_union([pa.field('member_0', pa.int64()), pa.field('member_1', pa.string())])"
        """
        unwrapped_type_hint = get_type_hint.unwrap_type_hint_wrappers(type_hint)
        if get_origin(unwrapped_type_hint) in (Union, UnionType):
            return self._convert_union_members(get_args(unwrapped_type_hint), config)

        return super()._convert_unannotated_type_hint(type_hint, config)

    def _convert_union_members(
        self, members: tuple[TypeForm[object], ...], config: PtFileConfig
    ) -> str:
        """Convert union members without coercing distinct Python types.

        Examples:
            (int, type(None)) -> 'pa.int64()'
            (int, float) -> "pa.dense_union([pa.field('member_0', pa.int64()), pa.field('member_1', pa.float64())])"
        """
        converted = tuple(
            dict.fromkeys(
                self.convert_type_hint(member, config)
                for member in members
                if member is not None and member is not type(None)
            )
        )

        return self._format_union_types(converted, config)

    def _format_union_types(
        self, converted: tuple[str, ...], config: PtFileConfig
    ) -> str:
        """Format distinct union types, using a single type when possible.

        Examples:
            () -> 'pa.null()'
            ('pa.int64()',) -> 'pa.int64()'
            ('pa.int64()', 'pa.string()')
                -> "pa.dense_union([pa.field('member_0', pa.int64()), pa.field('member_1', pa.string())])"
        """
        if not converted:
            return config.pyarrow_config.default_none_type

        if len(converted) == 1:
            return converted[0]

        if len(converted) > 128:
            raise ValueError(
                "PyArrow dense unions support at most 128 distinct member types"
            )

        fields = ", ".join(
            f"pa.field('member_{index}', {member})"
            for index, member in enumerate(converted)
        )
        return f"pa.dense_union([{fields}])"

    def _convert_any_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format opaque Any values using the configured type.

        Any, arbitrary objects, and callables default to a null-only type; configure
        a replacement when values must be retained.

        Examples:
            Any -> 'pa.null()'
        """
        return config.pyarrow_config.default_any_type

    def _convert_bool_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format bool using the configured type.

        Examples:
            bool -> 'pa.bool_()'
        """
        return config.pyarrow_config.default_bool_type

    def _convert_bytes_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format bytes using the configured type.

        Examples:
            bytes -> 'pa.binary()'
        """
        return config.pyarrow_config.default_bytes_type

    def _convert_callable_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format callable values using the configured type.

        Examples:
            Callable[[int], str] -> 'pa.null()'
        """
        return config.pyarrow_config.default_callable_type

    def _convert_complex_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format complex numbers using the configured type.

        Examples:
            complex -> 'pa.string()'
        """
        return config.pyarrow_config.default_complex_type

    def _convert_custom_object_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format custom objects using the configured type.

        Examples:
            CustomClass -> 'pa.null()'
        """
        return config.pyarrow_config.default_custom_object_type

    def _convert_date_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format date using the configured type.

        Examples:
            date -> 'pa.date32()'
        """
        return config.pyarrow_config.default_date_type

    def _convert_datetime_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format datetime using the configured type.

        Examples:
            datetime -> "pa.timestamp('us')"
        """
        return config.pyarrow_config.default_datetime_type

    def _convert_decimal_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format Decimal using the configured type.

        Examples:
            Decimal -> 'pa.string()'
        """
        return config.pyarrow_config.default_decimal_type

    def _convert_dict_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format mapping keys and values as a PyArrow map.

        Examples:
            dict[str, int] -> "pa.map_(pa.string(), cast('Any', pa.field('value', pa.int64(), nullable=False)))"
        """
        if config.pyarrow_config.default_dict_type is not None:
            return config.pyarrow_config.default_dict_type

        key_hint = get_type_hint.get_mapping_key_type_hint(type_hint)
        value_hint = get_type_hint.get_mapping_value_type_hint(type_hint)
        if is_type_hint.is_nullable_type_hint(key_hint):
            raise ValueError(
                f"PyArrow map keys cannot be nullable; got type_hint={type_hint!r}"
            )

        key_type = self.convert_type_hint(key_hint, config)
        if key_type == "pa.null()":
            raise ValueError(
                f"PyArrow map keys cannot use the null type; got type_hint={type_hint!r}"
            )

        value_type = self.convert_type_hint(value_hint, config)
        nullable = (
            is_type_hint.is_nullable_type_hint(value_hint) or value_type == "pa.null()"
        )
        return f"pa.map_({key_type}, cast('Any', pa.field('value', {value_type}, nullable={nullable})))"

    def _convert_enum_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format enum value types as a single type or dense union.

        Examples:
            Priority(IntEnum) -> 'pa.int64()'
        """
        value_types = tuple(
            dict.fromkeys(
                type(member.value) for member in cast("type[Enum]", type_hint)
            )
        )
        return self._convert_union_members(value_types, config)

    def _convert_float_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format float using the configured type.

        Examples:
            float -> 'pa.float64()'
        """
        return config.pyarrow_config.default_float_type

    def _convert_fraction_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format Fraction using the configured type.

        Examples:
            Fraction -> 'pa.string()'
        """
        return config.pyarrow_config.default_fraction_type

    def _convert_int_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format int using the configured type.

        Examples:
            int -> 'pa.int64()'
        """
        return config.pyarrow_config.default_int_type

    def _convert_ip_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format IP addresses using the configured type.

        Examples:
            IPv4Address -> 'pa.string()'
        """
        return config.pyarrow_config.default_ip_type

    def _convert_ip_range_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format IP networks using the configured type.

        Examples:
            IPv4Network -> 'pa.string()'
        """
        return config.pyarrow_config.default_ip_range_type

    def _convert_list_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format list-like elements as a PyArrow list.

        Examples:
            list[int] -> "pa.list_(pa.field('item', pa.int64(), nullable=False))"
        """
        element_hint = get_type_hint.get_list_like_type_hint(type_hint)
        return self._format_collection_type(type_hint, element_hint, config)

    def _convert_literal_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format literal value types as a single type or dense union.

        Examples:
            Literal['active', 'closed'] -> 'pa.string()'
        """
        value_types = tuple(dict.fromkeys(type(value) for value in get_args(type_hint)))
        return self._convert_union_members(value_types, config)

    def _convert_none_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format None using the configured type.

        Examples:
            NoneType -> 'pa.null()'
        """
        return config.pyarrow_config.default_none_type

    def _convert_pt_model_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Reference the model's generated schema, unless a storage override is set.

        Examples:
            SomeModel -> 'pa.struct(list(SOME_MODEL_PYARROW_SCHEMAS))'
        """
        if config.pyarrow_config.default_pt_model_type is not None:
            return config.pyarrow_config.default_pt_model_type

        model = cast("type[object]", type_hint)
        schemas_const = f"{camel_to_screaming_snake(format_python_model_name(model))}_PYARROW_SCHEMAS"
        return f"pa.struct(list({schemas_const}))"

    def _convert_set_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format set elements as a PyArrow list.

        Examples:
            set[int] -> "pa.list_(pa.field('item', pa.int64(), nullable=False))"
        """
        element_hint = get_type_hint.get_set_type_hint(type_hint)
        return self._format_collection_type(type_hint, element_hint, config)

    def _convert_str_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format strings, times, and timedeltas using their configured types.

        Examples:
            str -> 'pa.string()'
        """
        unwrapped = get_type_hint.unwrap_type_hint(type_hint)
        if isinstance(unwrapped, type) and issubclass(unwrapped, time):
            return config.pyarrow_config.default_time_type

        if isinstance(unwrapped, type) and issubclass(unwrapped, timedelta):
            return config.pyarrow_config.default_timedelta_type

        return config.pyarrow_config.default_string_type

    def _convert_str_secret_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format secret strings using the configured type.

        Examples:
            SecretStr -> 'pa.string()'
        """
        return config.pyarrow_config.default_string_secret_type

    def _convert_structured_type_hint(
        self, models: tuple[types.TypingSlopModel, ...], config: PtFileConfig
    ) -> str:
        """Format model variants using their configured types or struct expressions.

        Examples:
            (SomeModel,) -> 'pa.struct(list(SOME_MODEL_PYARROW_SCHEMAS))'
        """
        converted = tuple(
            dict.fromkeys(
                self._convert_pt_model_type_hint(model, config) for model in models
            )
        )
        return self._format_union_types(converted, config)

    def _convert_url_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format URLs using the configured type.

        Examples:
            AnyUrl -> 'pa.string()'
        """
        return config.pyarrow_config.default_url_type

    def _format_collection_type(
        self,
        type_hint: TypeForm[object],
        element_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format collection elements with their value nullability.

        Examples:
            list[int] -> "pa.list_(pa.field('item', pa.int64(), nullable=False))"
            list[int | None] -> "pa.list_(pa.field('item', pa.int64(), nullable=True))"
        """
        element_type = self.convert_type_hint(element_hint, config)
        factory = (
            config.pyarrow_config.default_pt_model_collection_type
            if get_python_type.get_collection_model_types(type_hint)
            else "list"
        )
        factory_name = "large_list" if factory == "large_list" else "list_"
        nullable = (
            is_type_hint.is_nullable_type_hint(element_hint)
            or element_type == "pa.null()"
        )
        return (
            f"pa.{factory_name}(pa.field('item', {element_type}, nullable={nullable}))"
        )
