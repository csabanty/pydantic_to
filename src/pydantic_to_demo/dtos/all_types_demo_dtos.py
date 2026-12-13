"""Shared helpers and nested DTOs for pydantic_to_demo all-types generators.

Core root entrypoints live in:
- all_types_demo_dtos_pydantic.py (AllTypesDemoModel, AllTypesDemoModelArbitrary)
- all_types_demo_dtos_dataclass.py (AllTypesDemoDataclass)
- all_types_demo_dtos_typedict.py (AllTypesDemoTypedDict)
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from enum import Enum, Flag, IntEnum, IntFlag
from typing import (
    Annotated,
    Any,
    Final,
    Generic,
    Literal,
    NamedTuple,
    NewType,
    TypeVar,
)

from pydantic import (
    Base64Encoder,
    BaseModel,
    ConfigDict,
    EncodedBytes,
    EncodedStr,
    Field,
    ImportString,
    conbytes,
    condate,
    condecimal,
    confloat,
    confrozenset,
    conint,
    conlist,
    conset,
    constr,
)
from pydantic.dataclasses import dataclass as pydantic_dataclass
from typing_extensions import NotRequired, Required, Self, TypeAliasType

from pydantic_to_demo.dtos.all_annotations_demo_dtos_pyarrow import (
    SerializedRecursivePyArrowAnnotation,
)

if sys.version_info >= (3, 11):
    from enum import StrEnum as StrEnum  # noqa: PLC0414 - keep alias for conditional re-export / 3.10 path
else:

    class _StrEnumFallback(str, Enum):
        """Minimal StrEnum stand-in for Python < 3.11."""

    StrEnum = _StrEnumFallback

# Pydantic requires typing_extensions.TypedDict on Python < 3.12.
if sys.version_info >= (3, 12):
    from typing import TypedDict
else:
    from typing_extensions import TypedDict

ALL_TYPES_CONBYTES_VALUE: Final = conbytes(min_length=1)
ALL_TYPES_CONDATE_VALUE: Final = condate()
ALL_TYPES_CONDECIMAL_VALUE: Final = condecimal(gt=0)
ALL_TYPES_CONFLOAT_VALUE: Final = confloat(gt=0)
ALL_TYPES_CONFROZENSET_VALUE: Final = confrozenset(str, min_length=1)
ALL_TYPES_CONINT_VALUE: Final = conint(gt=0)
ALL_TYPES_CONLIST_VALUE: Final = conlist(str, min_length=1)
ALL_TYPES_CONSET_VALUE: Final = conset(int, min_length=1)
ALL_TYPES_CONSTR_VALUE: Final = constr(min_length=1)
ALL_TYPES_ENCODED_BYTES_VALUE: Final = Annotated[
    bytes, EncodedBytes(encoder=Base64Encoder)
]
ALL_TYPES_ENCODED_STR_VALUE: Final = Annotated[str, EncodedStr(encoder=Base64Encoder)]
ALL_TYPES_IMPORT_STRING_VALUE: Final = Annotated[Any, ImportString]

# Keep typing.TypeVar / Generic (not PEP 695 type params) for Python 3.10+ library support.
_AllTypesDemoGenericParam = TypeVar("_AllTypesDemoGenericParam")
AllTypesDemoNewType = NewType("AllTypesDemoNewType", int)
AllTypesDemoTypeVar = TypeVar("AllTypesDemoTypeVar")

# These use the same runtime representation as PEP 695 aliases while remaining importable on Python 3.10.
AllTypesDemoScoreMap = TypeAliasType("AllTypesDemoScoreMap", dict[str, float])
AllTypesDemoUserId = TypeAliasType(
    "AllTypesDemoUserId", Annotated[str, Field(min_length=1)]
)


class AllTypesDemoCatVariant(BaseModel):
    """Cat variant with a literal discriminator for structured union coverage."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    kind: Literal["cat"]
    meows: bool


class AllTypesDemoCustomClass:
    """Arbitrary user-defined class used by AllTypesDemoModelArbitrary."""


class AllTypesDemoCustomGeneric(Generic[_AllTypesDemoGenericParam]):
    """User-defined generic class used by AllTypesDemoModelArbitrary."""


class AllTypesDemoDogVariant(BaseModel):
    """Dog variant sharing a discriminator with AllTypesDemoCatVariant."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    barks: bool
    kind: Literal["dog"]


# Keep (str, Enum) alongside AllTypesDemoExampleStrEnum so both legacy and StrEnum forms stay covered.
class AllTypesDemoExampleEnum(str, Enum):
    """Sample str Enum used by all-types demo DTOs."""

    ACTIVE = "active"
    CLOSED = "closed"


class AllTypesDemoExampleFlag(Flag):
    """Sample Flag used by AllTypesDemoModel."""

    READ = 1
    WRITE = 2


class AllTypesDemoExampleIntEnum(IntEnum):
    """Sample IntEnum used by all-types demo DTOs."""

    ONE = 1
    TWO = 2


class AllTypesDemoExampleIntFlag(IntFlag):
    """Sample IntFlag used by AllTypesDemoModel."""

    READ = 1
    WRITE = 2


class AllTypesDemoExampleNamedTuple(NamedTuple):
    """Sample NamedTuple used by AllTypesDemoModel."""

    x: int
    y: int


class AllTypesDemoExampleStrEnum(StrEnum):
    """Sample StrEnum used by all-types demo DTOs."""

    ACTIVE = "active"
    CLOSED = "closed"


class AllTypesDemoExampleTypedDict(TypedDict):
    """Sample TypedDict used by AllTypesDemoModel."""

    x: int
    y: int


class AllTypesDemoExampleTypedDictOptional(TypedDict, total=False):
    """Required and optional keys with nullable values independent of key presence."""

    age: NotRequired[int]
    inherited_optional: int
    name: Required[str | None]


class AllTypesDemoGenericModel(BaseModel, Generic[_AllTypesDemoGenericParam]):
    """Empty parameterized model covered by AllTypesDemoModel."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class AllTypesDemoInheritedTypedDict(AllTypesDemoExampleTypedDictOptional):
    """Inherited optional keys and explicit presence markers inside Annotated wrappers."""

    annotated_optional: Annotated[NotRequired[int], "optional-key"]
    annotated_required: Annotated[Required[str], "required-key"]
    nullable: str | None


class AllTypesDemoNestedModel(BaseModel):
    """Empty nested model covered by AllTypesDemoModel, AllTypesDemoDataclass, and AllTypesDemoTypedDict."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


@pydantic_dataclass(frozen=True, kw_only=True, slots=True)
class AllTypesDemoPydanticDataclass:
    """Empty Pydantic dataclass covered by AllTypesDemoModel, AllTypesDemoDataclass, and AllTypesDemoTypedDict."""


class AllTypesDemoSelfModel(BaseModel):
    """Tree node whose parent and children bind Self to this model."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    children: list[Annotated[Self, SerializedRecursivePyArrowAnnotation]] = Field(
        default_factory=list
    )
    parent: Annotated[Self | None, SerializedRecursivePyArrowAnnotation] = None
    value: int


@dataclass(frozen=True, kw_only=True, slots=True)
class AllTypesDemoStdDataclass:
    """Empty stdlib dataclass covered by AllTypesDemoModel, AllTypesDemoDataclass, and AllTypesDemoTypedDict."""
