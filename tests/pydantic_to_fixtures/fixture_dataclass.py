"""Dataclass covering representative supported field types."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from typing import (
    Annotated,
    Any,
    Literal,
)
from uuid import UUID

from pydantic import SecretStr

from pydantic_to_fixtures.fixture_types import (
    SupportedExampleEnum,
    SupportedExampleIntEnum,
    SupportedExampleStrEnum,
    SupportedNestedModel,
    SupportedPydanticDataclass,
    SupportedStdDataclass,
)


@dataclass(frozen=True, kw_only=True, slots=True)
class SupportedTypesDataclass:
    """Dataclass with one field per SUPPORTED_DATACLASS_TYPE_CASES entry.

    Nested expandable shells stay empty so elastic properties remain {} after fill-in,
    matching SupportedTypesModel's nested BaseModel pattern.
    """

    any_value: Any
    bool_value: bool
    bytes_value: bytes
    complex_value: complex
    date_value: date
    datetime_value: datetime
    decimal_value: Decimal
    dict_value: dict[str, int]
    enum_value: SupportedExampleEnum
    float_value: float
    frozenset_value: frozenset[str]
    int_enum: SupportedExampleIntEnum
    int_value: int
    list_value: list[str]
    literal_value: Literal["active", "closed"]
    nested_dataclass: SupportedStdDataclass
    nested_model: SupportedNestedModel
    nested_pydantic_dataclass: SupportedPydanticDataclass
    optional_int: int | None
    path_value: Path
    set_value: set[str]
    str_enum: SupportedExampleStrEnum
    str_value: str
    union_any: Any | int
    union_bool_int: bool | int
    union_date_datetime: date | datetime
    union_enum_int: SupportedExampleIntEnum | int
    union_float_int: float | int
    union_list: list[int] | list[str]
    union_literal_int: Literal[1, 2] | int  # noqa: PYI051 - intentional nonstandard Literal|int
    union_models: SupportedNestedModel | SupportedStdDataclass
    union_optional: int | str | None
    union_secret: SecretStr | str
    union_wrapped: Annotated[int | float | None, "choices"]
    uuid_value: UUID
