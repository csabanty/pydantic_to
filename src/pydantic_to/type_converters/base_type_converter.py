"""Base converter from PtType to a target schema type."""

from __future__ import annotations

import sys
from abc import ABC, abstractmethod
from collections.abc import Callable
from typing import Generic, TypeVar, cast

from pydantic import BaseModel
from typing_slop import get_python_type, get_type_hint, types

from pydantic_to.dtos.internal_dtos import PtType
from pydantic_to.pt_config.pt_config import PtFileConfig

if sys.version_info >= (
    3,
    15,
):  # pragma: no cover - Python version guard; avoid skewing coverage across versions
    from typing import TypeForm
else:  # pragma: no cover - Python version guard; avoid skewing coverage across versions
    from typing_extensions import TypeForm

# Keep typing.TypeVar / Generic (not PEP 695 type params) for Python 3.10+ library support.
ConvertedType = TypeVar("ConvertedType")


class BaseTypeConverter(ABC, Generic[ConvertedType]):
    """Convert type hints into a target schema representation.

    Examples:
        TypeConverterTypescript().convert_type_hint(bool, config) -> 'boolean'
        TypeConverterTypescript().convert_type_hint(list[str], config) -> 'string[]'
        TypeConverterTypescript().convert_type_hint(Any, config) -> 'unknown'
        TypeConverterElastic().convert_type_hint(int, config) -> {'type': 'long'}
        TypeConverterElastic().convert_type_hint(dict[str, float], config)
            -> ValueError
    """

    def convert_type_hint(  # noqa: PLR0912, PLR0911 - arguably more readable as one function
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> ConvertedType:
        """Convert a type hint into the target schema representation.

        Args:
            type_hint: Python type annotation to convert, e.g. list[str] or int | None.
            config: File configuration supplying target-specific conversion defaults.

        Returns:
            Target schema representation, e.g. 'string[]' or {'type': 'long'}.

        Raises:
            NotImplementedError: If type_hint resolves to an unsupported PtType.
        """
        unwrapped_type_hint = get_type_hint.unwrap_type_hint(type_hint)
        structured_models = get_python_type.get_model_types(unwrapped_type_hint)
        if structured_models:
            return self._convert_structured_type_hint(structured_models, config)

        pt_type = PtType.from_python_type(unwrapped_type_hint)

        if pt_type is PtType.ANY:
            return self._convert_any_type_hint(unwrapped_type_hint, config)

        if pt_type is PtType.BOOL:
            return self._convert_bool_type_hint(unwrapped_type_hint, config)

        if pt_type is PtType.BYTES:
            return self._convert_bytes_type_hint(unwrapped_type_hint, config)

        if pt_type is PtType.CALLABLE:
            return self._convert_callable_type_hint(unwrapped_type_hint, config)

        if pt_type is PtType.COMPLEX:
            return self._convert_complex_type_hint(unwrapped_type_hint, config)

        if pt_type is PtType.CUSTOM_OBJECT:
            return self._convert_custom_object_type_hint(unwrapped_type_hint, config)

        if pt_type is PtType.DATACLASS:
            return self._convert_pt_model_type_hint(unwrapped_type_hint, config)

        if pt_type is PtType.DATE:
            return self._convert_date_type_hint(unwrapped_type_hint, config)

        if pt_type is PtType.DATETIME:
            return self._convert_datetime_type_hint(unwrapped_type_hint, config)

        if pt_type is PtType.DECIMAL:
            return self._convert_decimal_type_hint(unwrapped_type_hint, config)

        if pt_type is PtType.DICT:
            return self._convert_dict_type_hint(unwrapped_type_hint, config)

        if pt_type is PtType.ENUM:
            return self._convert_enum_type_hint(unwrapped_type_hint, config)

        if pt_type is PtType.FLOAT:
            return self._convert_float_type_hint(unwrapped_type_hint, config)

        if pt_type is PtType.FRACTION:
            return self._convert_fraction_type_hint(unwrapped_type_hint, config)

        if pt_type is PtType.INT:
            return self._convert_int_type_hint(unwrapped_type_hint, config)

        if pt_type is PtType.IP:
            return self._convert_ip_type_hint(unwrapped_type_hint, config)

        if pt_type is PtType.IP_RANGE:
            return self._convert_ip_range_type_hint(unwrapped_type_hint, config)

        if pt_type is PtType.LIST:
            return self._convert_list_type_hint(unwrapped_type_hint, config)

        if pt_type is PtType.LITERAL:
            return self._convert_literal_type_hint(unwrapped_type_hint, config)

        if pt_type is PtType.NONE:
            return self._convert_none_type_hint(unwrapped_type_hint, config)

        if pt_type is PtType.PYDANTIC_MODEL:
            return self._convert_pt_model_type_hint(unwrapped_type_hint, config)

        if pt_type is PtType.SET:
            return self._convert_set_type_hint(unwrapped_type_hint, config)

        if pt_type is PtType.STR:
            return self._convert_str_type_hint(unwrapped_type_hint, config)

        if pt_type is PtType.STR_SECRET:
            return self._convert_str_secret_type_hint(unwrapped_type_hint, config)

        if pt_type is PtType.STR_SERIALIZED:
            return self._convert_str_type_hint(unwrapped_type_hint, config)

        if pt_type is PtType.TYPED_DICT:
            return self._convert_pt_model_type_hint(unwrapped_type_hint, config)

        if pt_type is PtType.URL:
            return self._convert_url_type_hint(unwrapped_type_hint, config)

        raise NotImplementedError(f"Unexpected PtType: {pt_type}")

    def _convert_annotated_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
        *,
        annotations: tuple[
            tuple[
                str,
                ConvertedType | None,
                Callable[[TypeForm[object], ConvertedType], ConvertedType],
            ],
            ...,
        ],
        output_name: str,
        value_name: str,
    ) -> ConvertedType:
        """Apply annotation replacements and modifiers around normal type conversion.

        Args:
            type_hint: Python type annotation to convert, e.g. Annotated[str, Marker].
            config: File configuration supplying target-specific conversion defaults.
            annotations: Annotation names, optional replacements, and modifier hooks in discovery order.
            output_name: Target format name used in conflict errors, e.g. 'Elasticsearch'.
            value_name: Target value name used in conflict errors, e.g. 'mapping'.

        Returns:
            Replacement or normally converted value after applying every modifier.

        Raises:
            ValueError: If multiple annotations replace the field's converted value.

        Examples:
            One replacement supplies the base value; all modifiers then apply in annotation order.
        """
        replacements = tuple(
            (name, replacement)
            for name, replacement, _modifier in annotations
            if replacement is not None
        )
        if len(replacements) > 1:
            annotation_names = tuple(name for name, _replacement in replacements)
            raise ValueError(
                f"Only one {output_name} annotation can replace a field {value_name}; "
                f"got annotations={annotation_names!r} for type_hint={type_hint!r}"
            )

        # modify the mapping/type/etc if needed
        converted_type = (
            replacements[0][1]
            if replacements
            else self._convert_unannotated_type_hint(type_hint, config)
        )
        for _name, _replacement, modify_func in annotations:
            converted_type = modify_func(type_hint, converted_type)

        return converted_type

    def _convert_unannotated_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> ConvertedType:
        """Convert a value before applying annotation modifiers.

        Converters may override this hook when they need to preserve information
        that normal PtType classification removes, such as nullable union members.

        Examples:
            TypeConverterTypescript: int | None -> 'number'
            TypeConverterElastic: int -> {'type': 'long'}
        """
        return BaseTypeConverter.convert_type_hint(self, type_hint, config)

    @abstractmethod
    def _convert_any_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> ConvertedType:
        """Format typing.Any into the target schema.

        Examples:
            TypeConverterTypescript: Any -> 'unknown'
            TypeConverterElastic: Any -> {'type': 'object', 'enabled': False}
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_bool_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> ConvertedType:
        """Format bool into the target schema.

        Examples:
            TypeConverterTypescript: bool -> 'boolean'
            TypeConverterElastic: bool -> {'type': 'boolean'}
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_bytes_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> ConvertedType:
        """Format bytes into the target schema.

        Examples:
            TypeConverterTypescript: bytes -> 'string'
            TypeConverterElastic: bytes -> {'type': 'keyword', 'ignore_above': 8191}
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_callable_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> ConvertedType:
        """Format Callable into the target schema.

        Examples:
            TypeConverterTypescript: Callable[[int], str] -> 'unknown'
            TypeConverterElastic: Callable[..., object]
                -> {'type': 'object', 'enabled': False}
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_complex_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> ConvertedType:
        """Format complex into the target schema.

        Examples:
            TypeConverterTypescript: complex -> 'string'
            TypeConverterElastic: complex
                -> {'type': 'keyword'}
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_custom_object_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> ConvertedType:
        """Format an arbitrary user-defined class/generic into the target schema.

        Examples:
            TypeConverterTypescript: CustomClass -> 'unknown'
            TypeConverterElastic: CustomClass -> {'type': 'object', 'enabled': False}
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_date_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> ConvertedType:
        """Format datetime.date into the target schema.

        Examples:
            TypeConverterTypescript: date -> 'string'
            TypeConverterElastic: date -> {'type': 'date'}
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_datetime_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> ConvertedType:
        """Format datetime.datetime into the target schema.

        Examples:
            TypeConverterTypescript: datetime -> 'string'
            TypeConverterElastic: datetime -> {'type': 'date'}
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_decimal_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> ConvertedType:
        """Format decimal.Decimal into the target schema.

        Examples:
            TypeConverterTypescript: Decimal -> 'string'
            TypeConverterElastic: Decimal -> {'type': 'keyword'}
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_dict_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> ConvertedType:
        """Format a dict/Mapping type hint into the target schema.

        A target may reject unmarked dictionaries until a default mapping or annotation is supplied.

        Examples:
            TypeConverterTypescript: dict[str, int] -> 'Record<string, number>'
            TypeConverterTypescript: dict[str, list[bool]] -> 'Record<string, boolean[]>'
            TypeConverterElastic: dict[str, float] -> ValueError
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_enum_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> ConvertedType:
        """Format an Enum into the target schema.

        Examples:
            TypeConverterTypescript: Color(str, Enum) -> "'active' | 'closed'"
            TypeConverterElastic: Priority(IntEnum) -> {'type': 'long'}
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_float_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> ConvertedType:
        """Format float into the target schema.

        Examples:
            TypeConverterTypescript: float -> 'number'
            TypeConverterElastic: float -> {'type': 'double'}
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_fraction_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> ConvertedType:
        """Format fractions.Fraction into the target schema independently of Decimal.

        Examples:
            TypeConverterTypescript: Fraction -> 'string'
            TypeConverterElastic: Fraction -> {'type': 'keyword'}
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_int_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> ConvertedType:
        """Format int into the target schema.

        Examples:
            TypeConverterTypescript: int -> 'number'
            TypeConverterElastic: int -> {'type': 'long'}
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_ip_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> ConvertedType:
        """Format an IP address into the target schema.

        Examples:
            TypeConverterTypescript: IPv4Address -> 'string'
            TypeConverterElastic: IPv4Address -> {'type': 'ip'}
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_ip_range_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> ConvertedType:
        """Format an IP network into the target schema.

        Examples:
            TypeConverterTypescript: IPv4Network -> 'string'
            TypeConverterElastic: IPv4Network -> {'type': 'ip_range'}
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_list_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> ConvertedType:
        """Format a list type hint into the target schema.

        Examples:
            TypeConverterTypescript: list[str] -> 'string[]'
            TypeConverterTypescript: list[SomeModel] -> 'SomeModel[]'
            TypeConverterElastic: list[str]
                -> {'type': 'text', 'fields': {'keyword': {'ignore_above': 256, 'type': 'keyword'}}}
            TypeConverterElastic: list[SomeModel]
                -> {'type': 'nested', 'properties': {...}}
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_literal_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> ConvertedType:
        """Format a Literal into the target schema.

        Examples:
            TypeConverterTypescript: Literal['a', 'b'] -> "'a' | 'b'"
            TypeConverterElastic: Literal[1, 2] -> {'type': 'long'}
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_none_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> ConvertedType:
        """Format None into the target schema.

        Examples:
            TypeConverterTypescript: NoneType -> 'null'
            TypeConverterElastic: NoneType -> {'type': 'object', 'enabled': False}
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_pt_model_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> ConvertedType:
        """Format a Pydantic model, dataclass, or TypedDict type into the target schema.

        Examples:
            TypeConverterTypescript: SomeModel -> 'SomeModel'
            TypeConverterElastic: SomeModel
                -> {'type': 'object', 'properties': {...}}
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_set_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> ConvertedType:
        """Format a set/frozenset type hint into the target schema.

        Examples:
            TypeConverterTypescript: set[str] -> 'string[]'
            TypeConverterTypescript: frozenset[int] -> 'number[]'
            TypeConverterElastic: set[str]
                -> {'type': 'text', 'fields': {'keyword': {'ignore_above': 256, 'type': 'keyword'}}}
            TypeConverterElastic: frozenset[int] -> {'type': 'long'}
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_str_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> ConvertedType:
        """Format str into the target schema.

        Examples:
            TypeConverterTypescript: str -> 'string'
            TypeConverterElastic: str
                -> {'type': 'text', 'fields': {'keyword': {'ignore_above': 256, 'type': 'keyword'}}}
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_str_secret_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> ConvertedType:
        """Format a masked Pydantic secret into the target schema.

        Examples:
            TypeConverterTypescript: SecretStr -> 'string'
            TypeConverterElastic: SecretStr
                -> {'type': 'keyword', 'index': False, 'doc_values': False}
        """
        raise NotImplementedError

    def _convert_structured_type_hint(
        self, models: tuple[types.TypingSlopModel, ...], config: PtFileConfig
    ) -> ConvertedType:
        """Format structured objects (Pydantic models, dataclasses, TypedDicts) via the model conversion hook."""
        return self._convert_pt_model_type_hint(models[0], config)

    @abstractmethod
    def _convert_url_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> ConvertedType:
        """Format pydantic.AnyUrl into the target schema.

        Examples:
            TypeConverterTypescript: AnyUrl -> 'string'
            TypeConverterElastic: AnyUrl
                -> {'type': 'keyword', 'ignore_above': 8191}
        """
        raise NotImplementedError

    def _model_class_from_type_hint(
        self, type_hint: TypeForm[object]
    ) -> type[BaseModel]:
        """Cast a Pydantic model, dataclass, or TypedDict type hint for class-name lookup."""
        return cast("type[BaseModel]", type_hint)
