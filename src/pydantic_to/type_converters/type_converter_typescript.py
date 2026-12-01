"""Convert PtType values into TypeScript type strings."""

from __future__ import annotations

from pydantic_to.dtos.pt_config import PydanticToFileConfig
from pydantic_to.type_converters.base_type_converter import BaseTypeConverter
from typing_utils import (
    get_enum_member_values,
    get_list_element_type,
    get_literal_values,
    get_mapping_key_type,
    get_mapping_value_type,
    get_set_element_type,
)


class TypeConverterTypescript(BaseTypeConverter[str]):
    """TypeScript type converter for core PtType values."""

    def _convert_any_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> str:
        """Format typing.Any as unknown.

        Examples:
            Any -> 'unknown'
        """
        return "unknown"

    def _convert_bool_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> str:
        """Format bool as boolean.

        Examples:
            bool -> 'boolean'
        """
        return "boolean"

    def _convert_bytes_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> str:
        """Format bytes as string (typically base64 in JSON).

        Examples:
            bytes -> 'string'
        """
        return "string"

    def _convert_callable_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> str:
        """Format Callable as unknown.

        Examples:
            Callable[[int], str] -> 'unknown'
        """
        return "unknown"

    def _convert_complex_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> str:
        """Format complex as string.

        Examples:
            complex -> 'string'
        """
        return "string"

    def _convert_custom_object_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> str:
        """Format arbitrary user types as unknown.

        Examples:
            CustomClass -> 'unknown'
            CustomGeneric[str] -> 'unknown'
        """
        return "unknown"

    def _convert_date_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> str:
        """Format date as string.

        Examples:
            date -> 'string'
        """
        return "string"

    def _convert_datetime_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> str:
        """Format datetime as string.

        Examples:
            datetime -> 'string'
        """
        return "string"

    def _convert_decimal_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> str:
        """Format Decimal as string.

        Examples:
            Decimal -> 'string'
        """
        return "string"

    def _convert_dict_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> str:
        """Format dict/Mapping as Record<Key, Value>.

        Examples:
            dict[str, int] -> 'Record<string, number>'
            dict[str, list[bool]] -> 'Record<string, boolean[]>'
            Mapping[str, SomeModel] -> 'Record<string, SomeModel>'
        """
        return (
            f"Record<{self.convert_type_hint(get_mapping_key_type(type_hint), config)}, "
            f"{self.convert_type_hint(get_mapping_value_type(type_hint), config)}>"
        )

    def _convert_enum_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> str:
        """Format Enum members as a literal union.

        Examples:
            Color(str, Enum) with values 'active','closed' -> "'active' | 'closed'"
            Priority(IntEnum) with values 1,2 -> '1 | 2'
        """
        return " | ".join(repr(value) for value in get_enum_member_values(type_hint))

    def _convert_float_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> str:
        """Format float as number.

        Examples:
            float -> 'number'
        """
        return "number"

    def _convert_int_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> str:
        """Format int as number.

        Examples:
            int -> 'number'
        """
        return "number"

    def _convert_ip_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> str:
        """Format an IP address as string.

        Examples:
            IPv4Address -> 'string'
            IPvAnyAddress -> 'string'
        """
        return "string"

    def _convert_ip_range_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> str:
        """Format an IP network as string.

        Examples:
            IPv4Network -> 'string'
            IPvAnyNetwork -> 'string'
        """
        return "string"

    def _convert_list_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> str:
        """Format list as ElementType[].

        Examples:
            list[str] -> 'string[]'
            list[int | None] -> 'number[]'
            list[SomeModel] -> 'SomeModel[]'
            list[list[bool]] -> 'boolean[][]'
        """
        return f"{self.convert_type_hint(get_list_element_type(type_hint), config)}[]"

    def _convert_literal_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> str:
        """Format Literal values as a TypeScript literal union.

        Examples:
            Literal['active', 'closed'] -> "'active' | 'closed'"
            Literal[1, 2] -> '1 | 2'
        """
        return " | ".join(repr(value) for value in get_literal_values(type_hint))

    def _convert_none_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> str:
        """Format None as null.

        Examples:
            NoneType -> 'null'
        """
        return "null"

    def _convert_pydantic_model_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> str:
        """Format a Pydantic model as its class name.

        Examples:
            SomeModel -> 'SomeModel'
            PtNestedExampleModel -> 'PtNestedExampleModel'
        """
        return self._model_class_from_type_hint(type_hint).__name__

    def _convert_set_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> str:
        """Format set/frozenset as ElementType[].

        Examples:
            set[int] -> 'number[]'
            frozenset[str] -> 'string[]'
        """
        return f"{self.convert_type_hint(get_set_element_type(type_hint), config)}[]"

    def _convert_str_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> str:
        """Format str as string.

        Examples:
            str -> 'string'
        """
        return "string"

    def _convert_str_secret_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> str:
        """Format masked Pydantic secrets as string.

        Examples:
            SecretStr -> 'string'
            SecretBytes -> 'string'
            Secret[str] -> 'string'
        """
        return "string"

    def _convert_url_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> str:
        """Format AnyUrl as string.

        Examples:
            AnyUrl -> 'string'
        """
        return "string"
