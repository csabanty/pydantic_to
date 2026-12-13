"""All-types dataclass demo DTO covering representative supported field types."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Annotated, Any, Literal
from uuid import UUID

from pydantic import SecretStr

from pydantic_to.pt_custom_annotations import PtElasticFlattenedDictField
from pydantic_to_demo.dtos.all_types_demo_dtos import (
    AllTypesDemoExampleEnum,
    AllTypesDemoExampleIntEnum,
    AllTypesDemoExampleStrEnum,
    AllTypesDemoNestedModel,
    AllTypesDemoPydanticDataclass,
    AllTypesDemoStdDataclass,
)


@dataclass(frozen=True, kw_only=True, slots=True)
class AllTypesDemoDataclass:
    """Dataclass covering representative supported Python and Pydantic field types."""

    any_value: Any
    bool_value: bool
    bytes_value: bytes
    complex_value: complex
    date_value: date
    datetime_value: datetime
    decimal_value: Decimal
    dict_value: Annotated[dict[str, int], PtElasticFlattenedDictField]
    enum_value: AllTypesDemoExampleEnum
    float_value: float
    frozenset_value: frozenset[str]
    int_enum: AllTypesDemoExampleIntEnum
    int_value: int
    list_value: list[str]
    literal_value: Literal["active", "closed"]
    nested_dataclass: AllTypesDemoStdDataclass
    nested_model: AllTypesDemoNestedModel
    nested_pydantic_dataclass: AllTypesDemoPydanticDataclass
    optional_int: int | None
    path_value: Path
    set_value: set[str]
    str_enum: AllTypesDemoExampleStrEnum
    str_value: str
    union_any: Any | int
    union_bool_int: bool | int
    union_date_datetime: date | datetime
    union_enum_int: AllTypesDemoExampleIntEnum | int
    union_float_int: float | int
    union_list: list[int] | list[str]
    union_literal_int: Literal[1, 2] | int  # noqa: PYI051 - intentional nonstandard Literal|int
    union_models: AllTypesDemoNestedModel | AllTypesDemoStdDataclass
    union_optional: int | str | None
    union_secret: SecretStr | str
    union_wrapped: Annotated[int | float | None, "choices"]
    uuid_value: UUID
