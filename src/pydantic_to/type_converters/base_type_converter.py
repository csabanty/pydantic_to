"""Base converter from PtType to a target schema type."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Generic, TypeVar, cast

from pydantic import BaseModel

from pydantic_to.dtos.internal_dtos import PtType
from pydantic_to.dtos.pt_config import PydanticToFileConfig
from typing_utils import get_type_from_type_hint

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
            -> NotImplementedError
    """

    def convert_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> ConvertedType:
        """Convert a full type hint by dispatching to a per-PtType hook.

        Examples:
            TypeConverterTypescript().convert_type_hint(bool, config) -> 'boolean'
            TypeConverterTypescript().convert_type_hint(list[int], config) -> 'number[]'
            TypeConverterTypescript().convert_type_hint(dict[str, bool], config)
                -> 'Record<string, boolean>'
            TypeConverterTypescript().convert_type_hint(Any, config) -> 'unknown'
            TypeConverterElastic().convert_type_hint(list[str], config)
                -> {'type': 'text', 'fields': {'keyword': {'type': 'keyword'}}}
            TypeConverterElastic().convert_type_hint(dict[str, float], config)
                -> NotImplementedError
        """
        python_type = get_type_from_type_hint(type_hint)
        pt_type = PtType.from_python_type(python_type)

        if pt_type is PtType.ANY:
            return self._convert_any_type_hint(python_type, config)

        if pt_type is PtType.BOOL:
            return self._convert_bool_type_hint(python_type, config)

        if pt_type is PtType.BYTES:
            return self._convert_bytes_type_hint(python_type, config)

        if pt_type is PtType.CALLABLE:
            return self._convert_callable_type_hint(python_type, config)

        if pt_type is PtType.COMPLEX:
            return self._convert_complex_type_hint(python_type, config)

        if pt_type is PtType.CUSTOM_OBJECT:
            return self._convert_custom_object_type_hint(python_type, config)

        if pt_type is PtType.DATACLASS:
            return self._convert_pydantic_model_type_hint(python_type, config)

        if pt_type is PtType.DATE:
            return self._convert_date_type_hint(python_type, config)

        if pt_type is PtType.DATETIME:
            return self._convert_datetime_type_hint(python_type, config)

        if pt_type is PtType.DECIMAL:
            return self._convert_decimal_type_hint(python_type, config)

        if pt_type is PtType.DICT:
            return self._convert_dict_type_hint(python_type, config)

        if pt_type is PtType.ENUM:
            return self._convert_enum_type_hint(python_type, config)

        if pt_type is PtType.FLOAT:
            return self._convert_float_type_hint(python_type, config)

        if pt_type is PtType.INT:
            return self._convert_int_type_hint(python_type, config)

        if pt_type is PtType.IP:
            return self._convert_ip_type_hint(python_type, config)

        if pt_type is PtType.IP_RANGE:
            return self._convert_ip_range_type_hint(python_type, config)

        if pt_type is PtType.LIST:
            return self._convert_list_type_hint(python_type, config)

        if pt_type is PtType.LITERAL:
            return self._convert_literal_type_hint(python_type, config)

        if pt_type is PtType.NONE:
            return self._convert_none_type_hint(python_type, config)

        if pt_type is PtType.PYDANTIC_MODEL:
            return self._convert_pydantic_model_type_hint(python_type, config)

        if pt_type is PtType.SET:
            return self._convert_set_type_hint(python_type, config)

        if pt_type is PtType.STR:
            return self._convert_str_type_hint(python_type, config)

        if pt_type is PtType.STR_SECRET:
            return self._convert_str_secret_type_hint(python_type, config)

        if pt_type is PtType.STR_SERIALIZED:
            return self._convert_str_type_hint(python_type, config)

        if pt_type is PtType.URL:
            return self._convert_url_type_hint(python_type, config)

        raise NotImplementedError(f"Unexpected PtType: {pt_type}")

    @abstractmethod
    def _convert_any_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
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
        type_hint: object,
        config: PydanticToFileConfig,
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
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> ConvertedType:
        """Format bytes into the target schema.

        Examples:
            TypeConverterTypescript: bytes -> 'string'
            TypeConverterElastic: bytes -> {'type': 'text', 'fields': {'keyword': {'type': 'keyword'}}}
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_callable_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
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
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> ConvertedType:
        """Format complex into the target schema.

        Examples:
            TypeConverterTypescript: complex -> 'string'
            TypeConverterElastic: complex
                -> {'type': 'text', 'fields': {'keyword': {'type': 'keyword'}}}
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_custom_object_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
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
        type_hint: object,
        config: PydanticToFileConfig,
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
        type_hint: object,
        config: PydanticToFileConfig,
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
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> ConvertedType:
        """Format decimal.Decimal into the target schema.

        Examples:
            TypeConverterTypescript: Decimal -> 'string'
            TypeConverterElastic: Decimal -> {'type': 'text', 'fields': {'keyword': {'type': 'keyword'}}}
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_dict_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> ConvertedType:
        """Format a dict/Mapping type hint into the target schema.

        Raise NotImplementedError when the target schema cannot express an unmarked
        dictionary without additional annotations.

        Examples:
            TypeConverterTypescript: dict[str, int] -> 'Record<string, number>'
            TypeConverterTypescript: dict[str, list[bool]] -> 'Record<string, boolean[]>'
            TypeConverterElastic: dict[str, float] -> NotImplementedError
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_enum_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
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
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> ConvertedType:
        """Format float into the target schema.

        Examples:
            TypeConverterTypescript: float -> 'number'
            TypeConverterElastic: float -> {'type': 'double'}
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_int_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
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
        type_hint: object,
        config: PydanticToFileConfig,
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
        type_hint: object,
        config: PydanticToFileConfig,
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
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> ConvertedType:
        """Format a list type hint into the target schema.

        Examples:
            TypeConverterTypescript: list[str] -> 'string[]'
            TypeConverterTypescript: list[SomeModel] -> 'SomeModel[]'
            TypeConverterElastic: list[str]
                -> {'type': 'text', 'fields': {'keyword': {'type': 'keyword'}}}
            TypeConverterElastic: list[SomeModel]
                -> {'type': 'nested', 'properties': {...}}
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_literal_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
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
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> ConvertedType:
        """Format None into the target schema.

        Examples:
            TypeConverterTypescript: NoneType -> 'null'
            TypeConverterElastic: NoneType -> {'type': 'object', 'enabled': False}
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_pydantic_model_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> ConvertedType:
        """Format a Pydantic model type into the target schema.

        Examples:
            TypeConverterTypescript: SomeModel -> 'SomeModel'
            TypeConverterElastic: SomeModel
                -> {'type': 'object', 'properties': {...}}
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_set_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> ConvertedType:
        """Format a set/frozenset type hint into the target schema.

        Examples:
            TypeConverterTypescript: set[str] -> 'string[]'
            TypeConverterTypescript: frozenset[int] -> 'number[]'
            TypeConverterElastic: set[str]
                -> {'type': 'text', 'fields': {'keyword': {'type': 'keyword'}}}
            TypeConverterElastic: frozenset[int] -> {'type': 'long'}
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_str_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> ConvertedType:
        """Format str into the target schema.

        Examples:
            TypeConverterTypescript: str -> 'string'
            TypeConverterElastic: str
                -> {'type': 'text', 'fields': {'keyword': {'type': 'keyword'}}}
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_str_secret_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> ConvertedType:
        """Format a masked Pydantic secret into the target schema.

        Examples:
            TypeConverterTypescript: SecretStr -> 'string'
            TypeConverterElastic: SecretStr
                -> {'type': 'keyword', 'index': False, 'doc_values': False}
        """
        raise NotImplementedError

    @abstractmethod
    def _convert_url_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> ConvertedType:
        """Format pydantic.AnyUrl into the target schema.

        Examples:
            TypeConverterTypescript: AnyUrl -> 'string'
            TypeConverterElastic: AnyUrl
                -> {'type': 'text', 'fields': {'keyword': {'type': 'keyword'}}}
        """
        raise NotImplementedError

    def _model_class_from_type_hint(self, type_hint: object) -> type[BaseModel]:
        """Cast a model type hint to type[BaseModel] after PtType.PYDANTIC_MODEL dispatch."""
        return cast(type[BaseModel], type_hint)
