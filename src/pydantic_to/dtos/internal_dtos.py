"""Internal DTOs for pydantic_to schema generation."""

from __future__ import annotations

from enum import Enum
from typing import get_origin

from pydantic_to.dtos.dtos_base import _FrozenPydanticModelBase
from typing_utils import (
    get_type_from_type_hint,
    is_any_type,
    is_bool_type,
    is_bytes_type,
    is_callable_type,
    is_complex_type,
    is_dataclass_type,
    is_date_type,
    is_datetime_type,
    is_decimal_type,
    is_dict_type,
    is_enum_type,
    is_float_type,
    is_int_type,
    is_ip_address_type,
    is_ip_network_type,
    is_list_type,
    is_literal_type,
    is_path_type,
    is_pydantic_model_type,
    is_secret_type,
    is_serialized_str_type,
    is_set_type,
    is_str_type,
    is_type_var_type,
    is_url_type,
)


class PtType(Enum):
    """Core Python/Pydantic types normalized for schema conversion."""

    ANY = "any"
    BOOL = "bool"
    BYTES = "bytes"
    CALLABLE = "callable"
    COMPLEX = "complex"
    CUSTOM_OBJECT = "custom_object"
    DATACLASS = "dataclass"
    DATE = "date"
    DATETIME = "datetime"
    DECIMAL = "decimal"
    DICT = "dict"
    ENUM = "enum"
    FLOAT = "float"
    INT = "int"
    IP = "ip"
    IP_RANGE = "ip_range"
    LIST = "list"
    LITERAL = "literal"
    NONE = "none"
    PYDANTIC_MODEL = "pydantic_model"
    SET = "set"
    STR = "str"
    STR_SECRET = "str_secret"  # nosec B105 - type classifier, not a credential.
    STR_SERIALIZED = "str_serialized"
    URL = "url"

    def is_expandable_object(self) -> bool:
        """Return True for nested BaseModel / dataclass object containers."""
        return self is PtType.DATACLASS or self is PtType.PYDANTIC_MODEL

    @classmethod
    def from_python_type(cls, python_type: object) -> PtType:
        """Map a Python/Pydantic type object to a PtType."""
        python_type = get_type_from_type_hint(python_type)

        if is_any_type(python_type):
            return cls.ANY

        if is_bool_type(python_type):
            return cls.BOOL

        if is_secret_type(python_type):
            return cls.STR_SECRET

        if is_bytes_type(python_type):
            return cls.BYTES

        if is_callable_type(python_type):
            return cls.CALLABLE

        if is_complex_type(python_type):
            return cls.COMPLEX

        if is_datetime_type(python_type):
            return cls.DATETIME

        if is_date_type(python_type):
            return cls.DATE

        if is_decimal_type(python_type):
            return cls.DECIMAL

        if is_dict_type(python_type):
            return cls.DICT

        # Enum before int: IntEnum subclasses int and would otherwise map to INT.
        if is_enum_type(python_type):
            return cls.ENUM

        if is_float_type(python_type):
            return cls.FLOAT

        if is_ip_address_type(python_type):
            return cls.IP

        if is_ip_network_type(python_type):
            return cls.IP_RANGE

        if is_int_type(python_type):
            return cls.INT

        if is_list_type(python_type):
            return cls.LIST

        # Literal before path/str: treat fixed literal sets like enum/str for schemas.
        if is_literal_type(python_type):
            return cls.LITERAL

        if is_path_type(python_type):
            return cls.STR

        if is_set_type(python_type):
            return cls.SET

        if python_type is type(None):
            return cls.NONE

        if is_serialized_str_type(python_type):
            return cls.STR_SERIALIZED

        if is_str_type(python_type):
            return cls.STR

        if is_url_type(python_type):
            return cls.URL

        if is_pydantic_model_type(python_type):
            return cls.PYDANTIC_MODEL

        if is_dataclass_type(python_type):
            return cls.DATACLASS

        if is_type_var_type(python_type):
            return cls.CUSTOM_OBJECT

        # Remaining user-defined classes and generics (CustomClass, CustomGeneric[T],
        # Union[int, str], tuple[str, int], type[str], Secret[str], ...).
        origin = get_origin(python_type)
        if isinstance(python_type, type) or origin is not None:
            return cls.CUSTOM_OBJECT

        raise NotImplementedError(f"Unexpected Python type: {python_type}")


class PtTraversedField(_FrozenPydanticModelBase):
    """One field discovered while walking a Pydantic model."""

    field_name: str
    field_path: str
    model_name: str
    nested_model_name: str | None
    optional: bool
    pt_type: PtType
    type_hint: object
