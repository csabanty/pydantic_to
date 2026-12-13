"""TypedDict covering representative supported field types."""

from __future__ import annotations

import sys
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
from typing_extensions import NotRequired, Required

from pydantic_to_fixtures.fixture_types import (
    SupportedExampleEnum,
    SupportedExampleIntEnum,
    SupportedExampleStrEnum,
    SupportedNestedModel,
    SupportedPydanticDataclass,
    SupportedStdDataclass,
)

# Pydantic requires typing_extensions.TypedDict on Python < 3.12.
if sys.version_info >= (3, 12):
    from typing import TypedDict
else:
    from typing_extensions import TypedDict


class SupportedTypesTypedDict(TypedDict):
    """TypedDict with one key per SUPPORTED_DATACLASS_TYPE_CASES entry.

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
    optional_int: NotRequired[int | None]
    path_value: Path
    set_value: set[str]
    str_enum: SupportedExampleStrEnum
    str_value: Required[str]
    union_any: Any | int
    union_bool_int: bool | int
    union_date_datetime: date | datetime
    union_enum_int: SupportedExampleIntEnum | int
    union_float_int: float | int
    union_list: list[int] | list[str]
    union_literal_int: Literal[1, 2] | int  # noqa: PYI051 - intentional nonstandard Literal|int
    union_models: SupportedNestedModel | SupportedStdDataclass
    union_optional: NotRequired[int | str | None]
    union_secret: SecretStr | str
    union_wrapped: NotRequired[Annotated[int | float | None, "choices"]]
    uuid_value: UUID
