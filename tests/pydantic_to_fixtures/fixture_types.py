"""Shared type definitions and aliases for supported-type fixtures."""

from __future__ import annotations

import sys
from dataclasses import dataclass
from datetime import date
from enum import Enum, Flag, IntEnum, IntFlag
from pathlib import Path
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
from uuid import UUID

from typing_extensions import NotRequired, Required, Self, TypeAliasType

if sys.version_info >= (3, 11):
    from enum import StrEnum
else:

    class StrEnum(str, Enum):
        """Minimal StrEnum stand-in for Python < 3.11."""


# Pydantic requires typing_extensions.TypedDict on Python < 3.12.
if sys.version_info >= (3, 12):
    from typing import TypedDict
else:
    from typing_extensions import TypedDict

from pydantic import (
    AnyUrl,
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
from pydantic.version import VERSION as _PYDANTIC_VERSION

# Added after pydantic 2.7 (lowest-deps floor); alias so collection still works there.
AnyWebsocketUrl: Any
FtpUrl: Any
SnowflakeDsn: Any
SocketPath: Any
UUID6: Any
UUID7: Any
UUID8: Any
WebsocketUrl: Any
try:
    from pydantic import (
        UUID6 as UUID6,  # noqa: PLC0414 - optional pydantic import alias
    )
    from pydantic import (
        UUID7 as UUID7,  # noqa: PLC0414 - optional pydantic import alias
    )
    from pydantic import (
        UUID8 as UUID8,  # noqa: PLC0414 - optional pydantic import alias
    )
    from pydantic import (
        AnyWebsocketUrl as AnyWebsocketUrl,  # noqa: PLC0414 - optional pydantic import alias
    )
    from pydantic import (
        FtpUrl as FtpUrl,  # noqa: PLC0414 - optional pydantic import alias
    )
    from pydantic import (
        SnowflakeDsn as SnowflakeDsn,  # noqa: PLC0414 - optional pydantic import alias
    )
    from pydantic import (
        SocketPath as SocketPath,  # noqa: PLC0414 - optional pydantic import alias
    )
    from pydantic import (
        WebsocketUrl as WebsocketUrl,  # noqa: PLC0414 - optional pydantic import alias
    )
except ImportError:
    UUID6 = UUID7 = UUID8 = UUID
    AnyWebsocketUrl = FtpUrl = SnowflakeDsn = WebsocketUrl = AnyUrl
    SocketPath = Path

# complex is a first-class pydantic field type only since 2.9; allow arbitrary on older floors.
_PYDANTIC_MAJOR_MINOR: Final[tuple[int, int]] = (
    int(_PYDANTIC_VERSION.split(".", maxsplit=2)[0]),
    int(_PYDANTIC_VERSION.split(".", maxsplit=2)[1]),
)
COMPLEX_NEEDS_ARBITRARY_TYPES: Final[bool] = _PYDANTIC_MAJOR_MINOR < (2, 9)

# Constrained aliases kept as module constants so model fields and registry rows share one object.
CONBYTES_VALUE: Final = conbytes(min_length=1)
CONDATE_VALUE: Final = condate()
CONDECIMAL_VALUE: Final = condecimal(gt=0)
CONFLOAT_VALUE: Final = confloat(gt=0)
CONFROZENSET_VALUE: Final = confrozenset(str, min_length=1)
CONINT_VALUE: Final = conint(gt=0)
CONLIST_VALUE: Final = conlist(str, min_length=1)
CONSET_VALUE: Final = conset(int, min_length=1)
CONSTR_VALUE: Final = constr(min_length=1)
# Encoded* need an EncoderProtocol; Base64Encoder matches Base64Bytes/Base64Str.
ENCODED_BYTES_VALUE: Final = Annotated[bytes, EncodedBytes(encoder=Base64Encoder)]
ENCODED_STR_VALUE: Final = Annotated[str, EncodedStr(encoder=Base64Encoder)]
# ImportString[T] expands to Annotated[T, ImportString]; use Annotated so mypy and
# identity-stable equality work (ImportString[Any] builds a fresh marker each call).
IMPORT_STRING_VALUE: Final = Annotated[Any, ImportString]
# NewType is an instance, not a class; keep one shared alias for registry + model field.
# Variable name must match the NewType string for mypy.
SupportedNewType = NewType("SupportedNewType", int)
# TypeVar is an instance; keep one shared alias for registry + model field.
SupportedTypeVar = TypeVar("SupportedTypeVar")
# Keep typing.TypeVar / Generic (not PEP 695 type params) for Python 3.10+ library support.
_SupportedGenericParam = TypeVar("_SupportedGenericParam")

# TypeAliasType is also the runtime representation of PEP 695 aliases on Python 3.12+.
# Use the backport constructor so these fixtures remain importable on Python 3.10.
SupportedScoreMap = TypeAliasType("SupportedScoreMap", dict[str, float])
SupportedUserId = TypeAliasType("SupportedUserId", Annotated[str, Field(min_length=1)])


class SupportedAliasedEnum(Enum):
    """Enum whose duplicate value is omitted during member iteration."""

    FIRST = "first"
    ALIAS = "first"  # noqa: PIE796 - intentional alias enum value
    SECOND = "second"


class SupportedBoolEnum(Enum):
    """Boolean values must not be classified as integer enum values."""

    FALSE = False
    TRUE = True


class SupportedCatVariant(BaseModel):
    """Cat variant with a literal discriminator for structured union coverage."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    kind: Literal["cat"]
    meows: bool


class SupportedCustomClass:
    """Arbitrary user-defined class used by SupportedTypesModelArbitrary."""


class SupportedCustomGeneric(Generic[_SupportedGenericParam]):
    """User-defined generic class used by SupportedTypesModelArbitrary."""


class SupportedDogVariant(BaseModel):
    """Dog variant sharing a discriminator with SupportedCatVariant."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    barks: bool
    kind: Literal["dog"]


class SupportedEmptyEnum(Enum):
    """Empty enum used to cover value extraction and scalar type defaults."""


class SupportedExampleDateEnum(date, Enum):
    """Date-valued enum that also matches the date predicate."""

    START = (2024, 1, 1)


# Keep (str, Enum) alongside SupportedExampleStrEnum so both legacy and StrEnum forms stay covered.
class SupportedExampleEnum(str, Enum):
    """Sample str Enum used by SupportedTypesModel."""

    ACTIVE = "active"
    CLOSED = "closed"


class SupportedExampleFlag(Flag):
    """Sample Flag used by SupportedTypesModel."""

    READ = 1
    WRITE = 2


class SupportedExampleIntEnum(IntEnum):
    """Sample IntEnum used by SupportedTypesModel."""

    ONE = 1
    TWO = 2


class SupportedExampleIntFlag(IntFlag):
    """Sample IntFlag used by SupportedTypesModel."""

    READ = 1
    WRITE = 2


class SupportedExampleNamedTuple(NamedTuple):
    """Sample NamedTuple used by SupportedTypesModel."""

    x: int
    y: int


class SupportedExampleStrEnum(StrEnum):
    """Sample StrEnum used by SupportedTypesModel."""

    ACTIVE = "active"
    CLOSED = "closed"


class SupportedExampleTypedDict(TypedDict):
    """Sample TypedDict used by SupportedTypesModel."""

    x: int
    y: int


class SupportedExampleTypedDictOptional(TypedDict, total=False):
    """Required and optional keys with nullable values independent of key presence."""

    age: NotRequired[int]
    inherited_optional: int
    name: Required[str | None]


class SupportedGenericModel(BaseModel, Generic[_SupportedGenericParam]):
    """Empty parameterized model so elastic properties stay {} after traversal fill-in."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class SupportedInheritedTypedDict(SupportedExampleTypedDictOptional):
    """Inherited optional keys and explicit presence markers inside Annotated wrappers."""

    annotated_optional: Annotated[NotRequired[int], "optional-key"]
    annotated_required: Annotated[Required[str], "required-key"]
    nullable: str | None


class SupportedMixedEnum(Enum):
    """Mixed scalar values use the string representation in schema conversion."""

    NUMBER = 1
    TEXT = "two"


class SupportedNestedModel(BaseModel):
    """Empty nested model so elastic properties stay {} after traversal fill-in."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


@pydantic_dataclass(frozen=True, kw_only=True, slots=True)
class SupportedPydanticDataclass:
    """Empty Pydantic dataclass so elastic properties stay {} after traversal fill-in."""


class SupportedSelfModel(BaseModel):
    """Tree node whose parent and children bind Self to this model."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    children: list[Self] = Field(default_factory=list)
    parent: Self | None = None
    value: int


@dataclass(frozen=True, kw_only=True, slots=True)
class SupportedStdDataclass:
    """Empty stdlib dataclass so elastic properties stay {} after traversal fill-in."""


@dataclass(frozen=True, kw_only=True, slots=True)
class SupportedStructuredDataclass:
    """Nullable values are independent of dataclass field defaults."""

    defaulted: str = "default"
    nullable: str | None
    required: str


# Re-exported optional pydantic names and shared constrained aliases used by fixture models.
__all__ = (
    "COMPLEX_NEEDS_ARBITRARY_TYPES",
    "CONBYTES_VALUE",
    "CONDATE_VALUE",
    "CONDECIMAL_VALUE",
    "CONFLOAT_VALUE",
    "CONFROZENSET_VALUE",
    "CONINT_VALUE",
    "CONLIST_VALUE",
    "CONSET_VALUE",
    "CONSTR_VALUE",
    "ENCODED_BYTES_VALUE",
    "ENCODED_STR_VALUE",
    "IMPORT_STRING_VALUE",
    "UUID6",
    "UUID7",
    "UUID8",
    "AnyWebsocketUrl",
    "FtpUrl",
    "SnowflakeDsn",
    "SocketPath",
    "WebsocketUrl",
)
