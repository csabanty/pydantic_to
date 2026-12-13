"""Convert PtType values into TypeScript type strings."""

from __future__ import annotations

import sys
from enum import Enum
from typing import Final, cast

from typing_slop import get_python_type, get_type_hint, get_type_value, types

from pydantic_to.pt_config.pt_config import PtFileConfig
from pydantic_to.pt_custom_annotations import PtCustomTypeScriptAnnotation
from pydantic_to.type_converters.base_type_converter import BaseTypeConverter

if sys.version_info >= (
    3,
    15,
):  # pragma: no cover - Python version guard; avoid skewing coverage across versions
    from typing import TypeForm
else:  # pragma: no cover - Python version guard; avoid skewing coverage across versions
    from typing_extensions import TypeForm


_ARRAY_ELEMENT_OPERATORS: Final[tuple[str, ...]] = (" | ", " & ", "=>")


class TypeConverterTypescript(BaseTypeConverter[str]):
    """TypeScript type converter for core PtType values."""

    def convert_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Convert a type hint into a TypeScript type, applying TypeScript annotations.

        Args:
            type_hint: Python type annotation to convert, e.g. list[str].
            config: File configuration supplying default TypeScript types.

        Returns:
            TypeScript type expression after applying annotation hooks.

        Raises:
            ValueError: If multiple annotations replace the field type.
            TypeError: If a TypeScript annotation is incompatible with the field type.

        Examples:
            Annotated[date, PtTypescriptDateField] -> 'Date'
            Annotated[list[int], PtTypescriptReadonlyField] -> 'Readonly<number[]>'
        """
        typescript_annotations = (
            PtCustomTypeScriptAnnotation.get_valid_custom_annotations(
                type_hint, recursive=False
            )
        )
        return self._convert_annotated_type_hint(
            type_hint,
            config,
            annotations=tuple(
                (
                    annotation.__name__,
                    annotation.get_new_default_type(type_hint),
                    annotation.modify_type,
                )
                for annotation in typescript_annotations
            ),
            output_name="TypeScript",
            value_name="type",
        )

    def _convert_any_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format typing.Any using the configured TypeScript type.

        Examples:
            Any -> 'unknown'
        """
        return config.typescript_config.default_any_type

    def _convert_bool_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format bool using the configured TypeScript type.

        Examples:
            bool -> 'boolean'
        """
        return config.typescript_config.default_bool_type

    def _convert_bytes_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format bytes using the configured TypeScript type (typically base64 in JSON).

        Examples:
            bytes -> 'string'
        """
        return config.typescript_config.default_bytes_type

    def _convert_callable_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format Callable using the configured TypeScript type.

        Examples:
            Callable[[int], str] -> 'unknown'
        """
        return config.typescript_config.default_callable_type

    def _convert_complex_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format complex using the configured TypeScript type.

        Examples:
            complex -> 'string'
        """
        return config.typescript_config.default_complex_type

    def _convert_custom_object_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format arbitrary user types using the configured TypeScript type.

        Examples:
            CustomClass -> 'unknown'
            CustomGeneric[str] -> 'unknown'
        """
        return config.typescript_config.default_custom_object_type

    def _convert_date_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format date using the configured TypeScript type.

        Examples:
            date -> 'string'
        """
        return config.typescript_config.default_date_type

    def _convert_datetime_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format datetime using the configured TypeScript type.

        Examples:
            datetime -> 'string'
        """
        return config.typescript_config.default_datetime_type

    def _convert_decimal_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format Decimal using the configured TypeScript type.

        Examples:
            Decimal -> 'string'
        """
        return config.typescript_config.default_decimal_type

    def _convert_dict_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format dict/Mapping using a configured type or an inferred Record<Key, Value>.

        Examples:
            dict[str, int] -> 'Record<string, number>'
            dict[str, list[bool]] -> 'Record<string, boolean[]>'
            Mapping[str, SomeModel] -> 'Record<string, SomeModel>'
        """
        if config.typescript_config.default_dict_type is not None:
            return config.typescript_config.default_dict_type

        return (
            f"Record<{self.convert_type_hint(get_type_hint.get_mapping_key_type_hint(type_hint), config)}, "
            f"{self.convert_type_hint(get_type_hint.get_mapping_value_type_hint(type_hint), config)}>"
        )

    def _convert_enum_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format Enum members as a literal union.

        Examples:
            Color(str, Enum) with values 'active','closed' -> "'active' | 'closed'"
            Priority(IntEnum) with values 1,2 -> '1 | 2'
        """
        return " | ".join(
            repr(get_type_value.get_enum_member_scalar_value(member))
            for member in cast("type[Enum]", type_hint)
        )

    def _convert_float_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format float using the configured TypeScript type.

        Examples:
            float -> 'number'
        """
        return config.typescript_config.default_float_type

    def _convert_fraction_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format Fraction using the configured TypeScript type.

        Examples:
            Fraction -> 'string'
        """
        return config.typescript_config.default_fraction_type

    def _convert_int_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format int using the configured TypeScript type.

        Examples:
            int -> 'number'
        """
        return config.typescript_config.default_int_type

    def _convert_ip_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format an IP address using the configured TypeScript type.

        Examples:
            IPv4Address -> 'string'
            IPvAnyAddress -> 'string'
        """
        return config.typescript_config.default_ip_type

    def _convert_ip_range_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format an IP network using the configured TypeScript type.

        Examples:
            IPv4Network -> 'string'
            IPvAnyNetwork -> 'string'
        """
        return config.typescript_config.default_ip_range_type

    def _convert_list_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format list elements using the configured collection type for structured models.

        Examples:
            list[str] -> 'string[]'
            list[int | None] -> 'number[]'
            list[SomeModel] -> 'SomeModel[]'
            list[list[bool]] -> 'boolean[][]'
        """
        element_type = self.convert_type_hint(
            get_type_hint.get_list_like_type_hint(type_hint), config
        )
        return self._format_collection_type(type_hint, element_type, config)

    def _convert_literal_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format Literal values as a TypeScript literal union.

        Examples:
            Literal['active', 'closed'] -> "'active' | 'closed'"
            Literal[1, 2] -> '1 | 2'
        """
        return " | ".join(
            repr(value) for value in get_type_value.get_literal_type_values(type_hint)
        )

    def _convert_none_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format None using the configured TypeScript type.

        Examples:
            NoneType -> 'null'
        """
        return config.typescript_config.default_none_type

    def _convert_pt_model_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format a Pydantic model, dataclass, or TypedDict using a configured type or its class name.

        Examples:
            SomeModel -> 'SomeModel'
            PtNestedExampleModel -> 'PtNestedExampleModel'
        """
        if config.typescript_config.default_pt_model_type is not None:
            return config.typescript_config.default_pt_model_type

        return self._model_class_from_type_hint(type_hint).__name__

    def _convert_set_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format set/frozenset elements using the configured collection type for structured models.

        Examples:
            set[int] -> 'number[]'
            frozenset[str] -> 'string[]'
        """
        element_type = self.convert_type_hint(
            get_type_hint.get_set_type_hint(type_hint), config
        )
        return self._format_collection_type(type_hint, element_type, config)

    def _convert_str_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format str using the configured TypeScript type.

        Examples:
            str -> 'string'
        """
        return config.typescript_config.default_string_type

    def _convert_str_secret_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format masked Pydantic secrets using the configured TypeScript type.

        Examples:
            SecretStr -> 'string'
            SecretBytes -> 'string'
            Secret[str] -> 'string'
        """
        return config.typescript_config.default_string_secret_type

    def _convert_structured_type_hint(
        self, models: tuple[types.TypingSlopModel, ...], config: PtFileConfig
    ) -> str:
        """Format structured union variants using a configured type or their emitted interface names."""
        if config.typescript_config.default_pt_model_type is not None:
            return config.typescript_config.default_pt_model_type

        return " | ".join(
            self._convert_pt_model_type_hint(model, config) for model in models
        )

    def _convert_url_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> str:
        """Format AnyUrl using the configured TypeScript type.

        Examples:
            AnyUrl -> 'string'
        """
        return config.typescript_config.default_url_type

    def _format_collection_type(
        self,
        type_hint: TypeForm[object],
        element_type: str,
        config: PtFileConfig,
    ) -> str:
        """Format collections using the configured wrapper for structured model elements.

        Scalar collections retain array syntax; structured collections share the option across Pydantic models, dataclasses, and TypedDicts, including nested collections.

        Examples:
            list[SomeModel] -> 'SomeModel[]' with Array, or 'ReadonlyArray<SomeModel>' with ReadonlyArray.
            list[str] -> 'string[]' with either collection setting.
        """
        array_type = (
            f"({element_type})[]"
            if any(operator in element_type for operator in _ARRAY_ELEMENT_OPERATORS)
            else f"{element_type}[]"
        )
        if not get_python_type.get_collection_model_types(type_hint):
            return array_type

        collection_types = {
            "Array": array_type,
            "ReadonlyArray": f"ReadonlyArray<{element_type}>",
        }
        return collection_types[
            config.typescript_config.default_pt_model_collection_type
        ]
