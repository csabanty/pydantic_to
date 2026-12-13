"""Shared helpers and nested DTOs for pydantic_to_demo excessive e2e generators.

Core root entrypoints live in:
- excessive_demo_dtos_pydantic.py (ExcessiveDemoModel)
- excessive_demo_dtos_dataclass.py (ExcessiveDemoPydanticDataclass, ExcessiveDemoStdDataclass)
- excessive_demo_dtos_typedict.py (ExcessiveDemoTypedDict)
"""

from __future__ import annotations

import sys
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum, IntEnum
from typing import (
    Annotated,
    Any,
    Literal,
    TypeAlias,
)

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    GetCoreSchemaHandler,
)
from pydantic.dataclasses import dataclass as pydantic_dataclass
from pydantic_core import CoreSchema, core_schema
from typing_extensions import TypeAliasType

if sys.version_info >= (3, 11):
    from enum import StrEnum as StrEnum  # noqa: PLC0414 - keep alias for conditional re-export / 3.10 path
else:

    class _StrEnumFallback(str, Enum):
        """Minimal StrEnum stand-in for Python < 3.11."""

    StrEnum = _StrEnumFallback

# Pydantic requires typing_extensions.TypedDict on Python < 3.12.
if sys.version_info >= (3, 12):
    from typing import NotRequired, Required, TypedDict
elif sys.version_info >= (3, 11):
    from typing import NotRequired, Required

    from typing_extensions import TypedDict
else:
    from typing_extensions import NotRequired, Required, TypedDict

try:
    # Demo-only; do not require annotated_types as a published pydantic_to dependency.
    from annotated_types import (  # pants: no-infer-dep
        Ge,
        Gt,
        Le,
        Len,
        Lt,
        MaxLen,
        MinLen,
        MultipleOf,
        Predicate,
    )

    _HAS_ANNOTATED_TYPES = True
except ImportError:
    Ge = Gt = Le = Len = Lt = MaxLen = MinLen = MultipleOf = Predicate = None  # type: ignore[assignment, misc]  # optional annotated_types fallback when package is not installed
    _HAS_ANNOTATED_TYPES = False

# Keep typing.TypeAlias (not PEP 695 `type`) as it can't be parsed the lowest Python versions
ExcessiveDemoAssignmentAlias: TypeAlias = list[str]
ExcessiveDemoIntListAlias: TypeAlias = list[int]

# These use the same runtime representation as PEP 695 aliases while remaining importable on Python 3.10.
ExcessiveDemoScoreMap = TypeAliasType("ExcessiveDemoScoreMap", dict[str, float])
ExcessiveDemoUserId = TypeAliasType(
    "ExcessiveDemoUserId", Annotated[str, Field(min_length=1)]
)


def excessive_demo_after_validator(value: str) -> str:
    """No-op AfterValidator used only to mark the annotation for coverage."""
    return value


def excessive_demo_before_validator(value: object) -> object:
    """No-op BeforeValidator used only to mark the annotation for coverage."""
    return value


def excessive_demo_core_schema(
    _source: type[Any], _handler: GetCoreSchemaHandler
) -> CoreSchema:
    """Build a string core schema for GetPydanticSchema coverage."""
    return core_schema.str_schema()


def excessive_demo_plain_serializer(value: str) -> str:
    """No-op PlainSerializer used only to mark the annotation for coverage."""
    return value


def excessive_demo_plain_validator(value: object) -> str:
    """No-op PlainValidator used only to mark the annotation for coverage."""
    return str(value)


def _excessive_demo_predicate(_value: str) -> bool:
    """Always-true Predicate used only to mark the annotation for coverage."""
    return True


def _excessive_demo_predicate_fallback(value: str) -> str:
    """AfterValidator stand-in when annotated-types Predicate is unavailable."""
    if not _excessive_demo_predicate(value):
        raise ValueError("predicate failed")
    return value


def excessive_demo_wrap_serializer(
    value: str, handler: Callable[[str], object]
) -> object:
    """No-op WrapSerializer used only to mark the annotation for coverage."""
    return handler(value)


def excessive_demo_wrap_validator(
    value: object, handler: Callable[[object], object]
) -> object:
    """No-op WrapValidator used only to mark the annotation for coverage."""
    return handler(value)


# Prefer annotated-types markers; fall back to Field/AfterValidator when that package is absent.
ExcessiveDemoAnnotatedStrLen: Any
ExcessiveDemoAnnotatedStrLenMinMax: Any
ExcessiveDemoAnnotatedIntBounds: Any
ExcessiveDemoAnnotatedPredicate: Any
if _HAS_ANNOTATED_TYPES:
    ExcessiveDemoAnnotatedStrLen = Annotated[str, MinLen(1), MaxLen(32)]
    ExcessiveDemoAnnotatedStrLenMinMax = Annotated[
        str, MinLen(1), MaxLen(32), Len(1, 32)
    ]
    ExcessiveDemoAnnotatedIntBounds = Annotated[
        int,
        Ge(0),
        Gt(-1),
        Le(100),
        Lt(101),
        MultipleOf(5),
    ]
    ExcessiveDemoAnnotatedPredicate = Annotated[
        str, Predicate(_excessive_demo_predicate)
    ]
else:
    ExcessiveDemoAnnotatedStrLen = Annotated[str, Field(min_length=1, max_length=32)]
    ExcessiveDemoAnnotatedStrLenMinMax = Annotated[
        str, Field(min_length=1, max_length=32)
    ]
    ExcessiveDemoAnnotatedIntBounds = Annotated[
        int,
        Field(ge=0, gt=-1, le=100, lt=101, multiple_of=5),
    ]
    ExcessiveDemoAnnotatedPredicate = Annotated[
        str, AfterValidator(_excessive_demo_predicate_fallback)
    ]


class ExcessiveDemoArbitraryMappedType:
    """Arbitrary class with custom Pydantic core-schema mapping/serialization."""

    @classmethod
    def __get_pydantic_core_schema__(
        cls, _source: type[Any], _handler: GetCoreSchemaHandler
    ) -> CoreSchema:
        """Treat instances as plain strings for Pydantic validation."""
        return core_schema.no_info_after_validator_function(
            lambda value: value,
            core_schema.str_schema(),
        )


class ExcessiveDemoCatVariant(BaseModel):
    """Discriminated-union cat variant for excessive demo DTOs."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    kind: Literal["cat"]
    meows: bool


class ExcessiveDemoDogVariant(BaseModel):
    """Discriminated-union dog variant for excessive demo DTOs."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    barks: bool
    kind: Literal["dog"]


class ExcessiveDemoIntEnum(IntEnum):
    """User-defined IntEnum covered by excessive demo DTOs."""

    HIGH = 2
    LOW = 1


class ExcessiveDemoNestedModel(BaseModel):
    """Nested BaseModel covered by excessive demo nested/list/set fields."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    flag: bool


@pydantic_dataclass(frozen=True, kw_only=True, slots=True)
class ExcessiveDemoNestedPydanticDataclass:
    """Nested Pydantic dataclass expanded inside excessive demo root DTOs."""

    flag: bool
    label: str


@dataclass(frozen=True, kw_only=True, slots=True)
class ExcessiveDemoNestedStdDataclass:
    """Nested stdlib dataclass expanded inside excessive demo root DTOs."""

    flag: bool
    label: str


class ExcessiveDemoNestedTypedDict(TypedDict):
    """Nested TypedDict with Required/NotRequired keys expanded inside excessive demo root DTOs."""

    age: NotRequired[int]
    name: Required[str]


class ExcessiveDemoPlainEnum(Enum):
    """User-defined Enum covered by excessive demo DTOs."""

    BLUE = "blue"
    RED = "red"


class ExcessiveDemoStrEnum(StrEnum):
    """User-defined StrEnum covered by excessive demo DTOs."""

    CLOSED = "closed"
    OPEN = "open"
