"""Shared supported Python/Pydantic type cases for typing_utils and downstream packages.

Add a new SupportedTypeCase here when introducing a type. Keep SupportedTypesModel /
SupportedTypesModelArbitrary fields in lockstep (same names, A-Z within each model).
Downstream packages like pydantic_to attach their own expected outputs from this registry
rather than inventing a parallel type list.
"""

from __future__ import annotations

import os
import sys
from collections import OrderedDict, deque
from collections.abc import (
    Callable,
    Hashable,
    Iterable,
    Mapping,
    MutableMapping,
    MutableSequence,
    Sequence,
)
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from enum import Enum, Flag, IntEnum, IntFlag
from fractions import Fraction
from ipaddress import (
    IPv4Address,
    IPv4Interface,
    IPv4Network,
    IPv6Address,
    IPv6Interface,
    IPv6Network,
)
from pathlib import Path, PurePath
from re import Pattern
from types import NoneType
from typing import (
    Annotated,
    Any,
    Final,
    Generic,
    Literal,
    NamedTuple,
    NewType,
    Optional,
    TypeVar,
    Union,
)
from uuid import UUID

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
    UUID1,
    UUID3,
    UUID4,
    UUID5,
    AmqpDsn,
    AnyHttpUrl,
    AnyUrl,
    AwareDatetime,
    Base64Bytes,
    Base64Encoder,
    Base64Str,
    Base64UrlBytes,
    Base64UrlStr,
    BaseModel,
    ByteSize,
    ClickHouseDsn,
    CockroachDsn,
    ConfigDict,
    DirectoryPath,
    EncodedBytes,
    EncodedStr,
    FilePath,
    FileUrl,
    FiniteFloat,
    FutureDate,
    FutureDatetime,
    HttpUrl,
    ImportString,
    IPvAnyAddress,
    IPvAnyInterface,
    IPvAnyNetwork,
    Json,
    KafkaDsn,
    MariaDBDsn,
    MongoDsn,
    MySQLDsn,
    NaiveDatetime,
    NatsDsn,
    NegativeFloat,
    NegativeInt,
    NewPath,
    NonNegativeFloat,
    NonNegativeInt,
    NonPositiveFloat,
    NonPositiveInt,
    PastDate,
    PastDatetime,
    PaymentCardNumber,
    PositiveFloat,
    PositiveInt,
    PostgresDsn,
    RedisDsn,
    RootModel,
    Secret,
    SecretBytes,
    SecretStr,
    StrictBool,
    StrictBytes,
    StrictFloat,
    StrictInt,
    StrictStr,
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
        UUID6 as UUID6,
    )
    from pydantic import (
        UUID7 as UUID7,
    )
    from pydantic import (
        UUID8 as UUID8,
    )
    from pydantic import (
        AnyWebsocketUrl as AnyWebsocketUrl,
    )
    from pydantic import (
        FtpUrl as FtpUrl,
    )
    from pydantic import (
        SnowflakeDsn as SnowflakeDsn,
    )
    from pydantic import (
        SocketPath as SocketPath,
    )
    from pydantic import (
        WebsocketUrl as WebsocketUrl,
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
_COMPLEX_NEEDS_ARBITRARY_TYPES: Final[bool] = _PYDANTIC_MAJOR_MINOR < (2, 9)

# Constrained aliases kept as module constants so model fields and registry rows share one object.
_CONBYTES_VALUE: Final = conbytes(min_length=1)
_CONDATE_VALUE: Final = condate()
_CONDECIMAL_VALUE: Final = condecimal(gt=0)
_CONFLOAT_VALUE: Final = confloat(gt=0)
_CONFROZENSET_VALUE: Final = confrozenset(str, min_length=1)
_CONINT_VALUE: Final = conint(gt=0)
_CONLIST_VALUE: Final = conlist(str, min_length=1)
_CONSET_VALUE: Final = conset(int, min_length=1)
_CONSTR_VALUE: Final = constr(min_length=1)
# Encoded* need an EncoderProtocol; Base64Encoder matches Base64Bytes/Base64Str.
_ENCODED_BYTES_VALUE: Final = Annotated[bytes, EncodedBytes(encoder=Base64Encoder)]
_ENCODED_STR_VALUE: Final = Annotated[str, EncodedStr(encoder=Base64Encoder)]
# ImportString[T] expands to Annotated[T, ImportString]; use Annotated so mypy and
# identity-stable equality work (ImportString[Any] builds a fresh marker each call).
_IMPORT_STRING_VALUE: Final = Annotated[Any, ImportString]
# NewType is an instance, not a class; keep one shared alias for registry + model field.
# Variable name must match the NewType string for mypy.
SupportedNewType = NewType("SupportedNewType", int)
# TypeVar is an instance; keep one shared alias for registry + model field.
SupportedTypeVar = TypeVar("SupportedTypeVar")
# Keep typing.TypeVar / Generic (not PEP 695 type params) for Python 3.10+ library support.
_SupportedGenericParam = TypeVar("_SupportedGenericParam")


class SupportedCustomClass:
    """Arbitrary user-defined class used by SupportedTypesModelArbitrary."""


class SupportedCustomGeneric(Generic[_SupportedGenericParam]):
    """User-defined generic class used by SupportedTypesModelArbitrary."""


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


class SupportedGenericModel(BaseModel, Generic[_SupportedGenericParam]):
    """Empty parameterized model so elastic properties stay {} after traversal fill-in."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class SupportedNestedModel(BaseModel):
    """Empty nested model so elastic properties stay {} after traversal fill-in."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


@pydantic_dataclass(frozen=True, kw_only=True, slots=True)
class SupportedPydanticDataclass:
    """Empty Pydantic dataclass so elastic properties stay {} after traversal fill-in."""


@dataclass(frozen=True, kw_only=True, slots=True)
class SupportedStdDataclass:
    """Empty stdlib dataclass so elastic properties stay {} after traversal fill-in."""


@dataclass(frozen=True, kw_only=True, slots=True)
class SupportedTypeCase:
    """One supported Python/Pydantic type and its typing_utils expectations."""

    field_name: str
    is_dataclass: bool
    is_date: bool
    is_numeric: bool
    is_optional: bool
    is_pydantic: bool
    python_type: object
    requires_arbitrary: bool
    unwrapped_type: object


def require_unique_supported_type_field_names(
    field_names: Sequence[str],
    *,
    registry_name: str,
) -> None:
    """Raise ValueError when field_name values are duplicated in a type registry.

    field_name is the shared key across SupportedTypesModel, schema/constants generation,
    and pydantic_to output tables, so duplicates break lockstep and parametrize ids.
    """
    seen_field_names: set[str] = set()
    duplicate_field_names: list[str] = []

    for field_name in field_names:
        if field_name in seen_field_names:
            duplicate_field_names.append(field_name)
        else:
            seen_field_names.add(field_name)

    if duplicate_field_names:
        raise ValueError(
            f"{registry_name} has duplicate field_name values: "
            f"{tuple(sorted(set(duplicate_field_names)))!r}"
        )


def _case(
    *,
    field_name: str,
    python_type: object,
    unwrapped_type: object,
    is_dataclass: bool = False,
    is_date: bool = False,
    is_numeric: bool = False,
    is_optional: bool = False,
    is_pydantic: bool = False,
    requires_arbitrary: bool = False,
) -> SupportedTypeCase:
    """Build a SupportedTypeCase with common False defaults."""
    return SupportedTypeCase(
        field_name=field_name,
        is_dataclass=is_dataclass,
        is_date=is_date,
        is_numeric=is_numeric,
        is_optional=is_optional,
        is_pydantic=is_pydantic,
        python_type=python_type,
        requires_arbitrary=requires_arbitrary,
        unwrapped_type=unwrapped_type,
    )


# Keep lexicographical by field_name so model fields and assertions stay stable.
SUPPORTED_TYPE_CASES: Final[tuple[SupportedTypeCase, ...]] = (
    _case(field_name="amqp_dsn", python_type=AmqpDsn, unwrapped_type=AmqpDsn),
    _case(field_name="any_http_url", python_type=AnyHttpUrl, unwrapped_type=AnyHttpUrl),
    _case(field_name="any_url", python_type=AnyUrl, unwrapped_type=AnyUrl),
    _case(field_name="any_value", python_type=Any, unwrapped_type=Any),
    _case(
        field_name="any_websocket_url",
        python_type=AnyWebsocketUrl,
        unwrapped_type=AnyWebsocketUrl,
    ),
    _case(
        field_name="aware_datetime",
        python_type=AwareDatetime,
        unwrapped_type=AwareDatetime,
        is_date=True,
    ),
    _case(field_name="base64_bytes", python_type=Base64Bytes, unwrapped_type=bytes),
    _case(field_name="base64_str", python_type=Base64Str, unwrapped_type=str),
    _case(
        field_name="base64_url_bytes",
        python_type=Base64UrlBytes,
        unwrapped_type=bytes,
    ),
    _case(field_name="base64_url_str", python_type=Base64UrlStr, unwrapped_type=str),
    _case(
        field_name="base_model",
        python_type=SupportedNestedModel,
        unwrapped_type=SupportedNestedModel,
        is_pydantic=True,
    ),
    _case(field_name="bool_value", python_type=bool, unwrapped_type=bool),
    _case(
        field_name="byte_size",
        python_type=ByteSize,
        unwrapped_type=ByteSize,
        is_numeric=True,
    ),
    _case(field_name="bytes_value", python_type=bytes, unwrapped_type=bytes),
    _case(
        field_name="callable_value",
        python_type=Callable[[int], str],
        unwrapped_type=Callable[[int], str],
        requires_arbitrary=True,
    ),
    _case(
        field_name="clickhouse_dsn",
        python_type=ClickHouseDsn,
        unwrapped_type=ClickHouseDsn,
    ),
    _case(
        field_name="cockroach_dsn",
        python_type=CockroachDsn,
        unwrapped_type=CockroachDsn,
    ),
    _case(
        field_name="complex_value",
        python_type=complex,
        unwrapped_type=complex,
        is_numeric=True,
    ),
    _case(
        field_name="conbytes_value",
        python_type=_CONBYTES_VALUE,
        unwrapped_type=bytes,
    ),
    _case(
        field_name="condate_value",
        python_type=_CONDATE_VALUE,
        unwrapped_type=date,
        is_date=True,
    ),
    _case(
        field_name="condecimal_value",
        python_type=_CONDECIMAL_VALUE,
        unwrapped_type=Decimal,
        is_numeric=True,
    ),
    _case(
        field_name="confloat_value",
        python_type=_CONFLOAT_VALUE,
        unwrapped_type=float,
        is_numeric=True,
    ),
    _case(
        field_name="confrozenset_value",
        python_type=_CONFROZENSET_VALUE,
        unwrapped_type=frozenset[str],
    ),
    _case(
        field_name="conint_value",
        python_type=_CONINT_VALUE,
        unwrapped_type=int,
        is_numeric=True,
    ),
    _case(
        field_name="conlist_value",
        python_type=_CONLIST_VALUE,
        unwrapped_type=list[str],
    ),
    _case(
        field_name="conset_value",
        python_type=_CONSET_VALUE,
        unwrapped_type=set[int],
    ),
    _case(field_name="constr_value", python_type=_CONSTR_VALUE, unwrapped_type=str),
    _case(
        field_name="custom_class",
        python_type=SupportedCustomClass,
        unwrapped_type=SupportedCustomClass,
        requires_arbitrary=True,
    ),
    _case(
        field_name="custom_generic",
        python_type=SupportedCustomGeneric[str],
        unwrapped_type=SupportedCustomGeneric[str],
        requires_arbitrary=True,
    ),
    _case(
        field_name="date_value",
        python_type=date,
        unwrapped_type=date,
        is_date=True,
    ),
    _case(
        field_name="datetime_value",
        python_type=datetime,
        unwrapped_type=datetime,
        is_date=True,
    ),
    _case(
        field_name="decimal_value",
        python_type=Decimal,
        unwrapped_type=Decimal,
        is_numeric=True,
    ),
    _case(
        field_name="deque_value",
        python_type=deque[str],
        unwrapped_type=deque[str],
    ),
    _case(
        field_name="dict_value",
        python_type=dict[str, int],
        unwrapped_type=dict[str, int],
    ),
    _case(
        field_name="directory_path",
        python_type=DirectoryPath,
        unwrapped_type=Path,
    ),
    _case(
        field_name="encoded_bytes",
        python_type=_ENCODED_BYTES_VALUE,
        unwrapped_type=bytes,
    ),
    _case(
        field_name="encoded_str",
        python_type=_ENCODED_STR_VALUE,
        unwrapped_type=str,
    ),
    _case(
        field_name="enum_value",
        python_type=SupportedExampleEnum,
        unwrapped_type=SupportedExampleEnum,
    ),
    _case(
        field_name="file_path",
        python_type=FilePath,
        unwrapped_type=Path,
    ),
    _case(field_name="file_url", python_type=FileUrl, unwrapped_type=FileUrl),
    _case(
        field_name="finite_float",
        python_type=FiniteFloat,
        unwrapped_type=float,
        is_numeric=True,
    ),
    _case(
        field_name="flag_value",
        python_type=SupportedExampleFlag,
        unwrapped_type=SupportedExampleFlag,
    ),
    _case(
        field_name="float_value",
        python_type=float,
        unwrapped_type=float,
        is_numeric=True,
    ),
    _case(
        field_name="fraction_value",
        python_type=Fraction,
        unwrapped_type=Fraction,
        is_numeric=True,
    ),
    _case(
        field_name="frozenset_value",
        python_type=frozenset[str],
        unwrapped_type=frozenset[str],
    ),
    _case(field_name="ftp_url", python_type=FtpUrl, unwrapped_type=FtpUrl),
    _case(
        field_name="future_date",
        python_type=FutureDate,
        unwrapped_type=FutureDate,
        is_date=True,
    ),
    _case(
        field_name="future_datetime",
        python_type=FutureDatetime,
        unwrapped_type=FutureDatetime,
        is_date=True,
    ),
    _case(
        field_name="generic_model",
        python_type=SupportedGenericModel[str],
        unwrapped_type=SupportedGenericModel[str],
        is_pydantic=True,
    ),
    _case(
        field_name="hashable_value",
        python_type=Hashable,
        unwrapped_type=Hashable,
    ),
    _case(field_name="http_url", python_type=HttpUrl, unwrapped_type=HttpUrl),
    _case(
        field_name="import_string",
        python_type=_IMPORT_STRING_VALUE,
        unwrapped_type=Any,
    ),
    _case(
        field_name="int_enum",
        python_type=SupportedExampleIntEnum,
        unwrapped_type=SupportedExampleIntEnum,
        is_numeric=True,
    ),
    _case(
        field_name="int_flag",
        python_type=SupportedExampleIntFlag,
        unwrapped_type=SupportedExampleIntFlag,
        is_numeric=True,
    ),
    _case(
        field_name="int_value",
        python_type=int,
        unwrapped_type=int,
        is_numeric=True,
    ),
    _case(
        field_name="ipv4_address",
        python_type=IPv4Address,
        unwrapped_type=IPv4Address,
    ),
    _case(
        field_name="ipv4_interface",
        python_type=IPv4Interface,
        unwrapped_type=IPv4Interface,
    ),
    _case(
        field_name="ipv4_network",
        python_type=IPv4Network,
        unwrapped_type=IPv4Network,
    ),
    _case(
        field_name="ipv6_address",
        python_type=IPv6Address,
        unwrapped_type=IPv6Address,
    ),
    _case(
        field_name="ipv6_interface",
        python_type=IPv6Interface,
        unwrapped_type=IPv6Interface,
    ),
    _case(
        field_name="ipv6_network",
        python_type=IPv6Network,
        unwrapped_type=IPv6Network,
    ),
    _case(
        field_name="ipv_any_address",
        python_type=IPvAnyAddress,
        unwrapped_type=IPvAnyAddress,
    ),
    _case(
        field_name="ipv_any_interface",
        python_type=IPvAnyInterface,
        unwrapped_type=IPvAnyInterface,
    ),
    _case(
        field_name="ipv_any_network",
        python_type=IPvAnyNetwork,
        unwrapped_type=IPvAnyNetwork,
    ),
    _case(
        field_name="iterable_value",
        python_type=Iterable[str],
        unwrapped_type=Iterable[str],
    ),
    _case(
        field_name="json_typed",
        python_type=Json[str],
        unwrapped_type=str,
    ),
    _case(field_name="kafka_dsn", python_type=KafkaDsn, unwrapped_type=KafkaDsn),
    _case(
        field_name="list_value",
        python_type=list[str],
        unwrapped_type=list[str],
    ),
    _case(
        field_name="literal_value",
        python_type=Literal["active", "closed"],
        unwrapped_type=Literal["active", "closed"],
    ),
    _case(
        field_name="mapping_value",
        python_type=Mapping[str, int],
        unwrapped_type=Mapping[str, int],
    ),
    _case(
        field_name="mariadb_dsn",
        python_type=MariaDBDsn,
        unwrapped_type=MariaDBDsn,
    ),
    _case(field_name="mongo_dsn", python_type=MongoDsn, unwrapped_type=MongoDsn),
    _case(
        field_name="mutable_mapping",
        python_type=MutableMapping[str, int],
        unwrapped_type=MutableMapping[str, int],
    ),
    _case(
        field_name="mutable_sequence",
        python_type=MutableSequence[str],
        unwrapped_type=MutableSequence[str],
    ),
    _case(field_name="mysql_dsn", python_type=MySQLDsn, unwrapped_type=MySQLDsn),
    _case(
        field_name="naive_datetime",
        python_type=NaiveDatetime,
        unwrapped_type=NaiveDatetime,
        is_date=True,
    ),
    _case(
        field_name="named_tuple",
        python_type=SupportedExampleNamedTuple,
        unwrapped_type=SupportedExampleNamedTuple,
    ),
    _case(field_name="nats_dsn", python_type=NatsDsn, unwrapped_type=NatsDsn),
    _case(
        field_name="negative_float",
        python_type=NegativeFloat,
        unwrapped_type=float,
        is_numeric=True,
    ),
    _case(
        field_name="negative_int",
        python_type=NegativeInt,
        unwrapped_type=int,
        is_numeric=True,
    ),
    _case(
        field_name="new_path",
        python_type=NewPath,
        unwrapped_type=Path,
    ),
    _case(
        field_name="new_type",
        python_type=SupportedNewType,
        unwrapped_type=int,
        is_numeric=True,
    ),
    _case(
        field_name="non_negative_float",
        python_type=NonNegativeFloat,
        unwrapped_type=float,
        is_numeric=True,
    ),
    _case(
        field_name="non_negative_int",
        python_type=NonNegativeInt,
        unwrapped_type=int,
        is_numeric=True,
    ),
    _case(
        field_name="non_positive_float",
        python_type=NonPositiveFloat,
        unwrapped_type=float,
        is_numeric=True,
    ),
    _case(
        field_name="non_positive_int",
        python_type=NonPositiveInt,
        unwrapped_type=int,
        is_numeric=True,
    ),
    _case(
        field_name="none_value",
        python_type=NoneType,
        unwrapped_type=NoneType,
    ),
    _case(
        field_name="optional_int",
        python_type=Optional[int],  # noqa: UP045 (intentionally cover legacy Optional)
        unwrapped_type=int,
        is_numeric=True,
        is_optional=True,
    ),
    _case(
        field_name="ordered_dict",
        python_type=OrderedDict[str, int],
        unwrapped_type=OrderedDict[str, int],
    ),
    _case(
        field_name="past_date",
        python_type=PastDate,
        unwrapped_type=PastDate,
        is_date=True,
    ),
    _case(
        field_name="past_datetime",
        python_type=PastDatetime,
        unwrapped_type=PastDatetime,
        is_date=True,
    ),
    _case(
        field_name="path_like",
        python_type=os.PathLike[str],
        unwrapped_type=os.PathLike[str],
    ),
    _case(
        field_name="path_value",
        python_type=Path,
        unwrapped_type=Path,
    ),
    _case(
        field_name="pattern_value",
        python_type=Pattern[str],
        unwrapped_type=Pattern[str],
    ),
    _case(
        field_name="payment_card_number",
        python_type=PaymentCardNumber,
        unwrapped_type=PaymentCardNumber,
    ),
    _case(
        field_name="positive_float",
        python_type=PositiveFloat,
        unwrapped_type=float,
        is_numeric=True,
    ),
    _case(
        field_name="positive_int",
        python_type=PositiveInt,
        unwrapped_type=int,
        is_numeric=True,
    ),
    _case(
        field_name="postgres_dsn",
        python_type=PostgresDsn,
        unwrapped_type=PostgresDsn,
    ),
    _case(
        field_name="pure_path",
        python_type=PurePath,
        unwrapped_type=PurePath,
    ),
    _case(
        field_name="pydantic_dataclass",
        python_type=SupportedPydanticDataclass,
        unwrapped_type=SupportedPydanticDataclass,
        is_dataclass=True,
    ),
    _case(field_name="redis_dsn", python_type=RedisDsn, unwrapped_type=RedisDsn),
    _case(
        field_name="root_model",
        python_type=RootModel[str],
        unwrapped_type=RootModel[str],
    ),
    _case(
        field_name="secret_bytes",
        python_type=SecretBytes,
        unwrapped_type=SecretBytes,
    ),
    _case(
        field_name="secret_generic",
        python_type=Secret[str],
        unwrapped_type=Secret[str],
    ),
    _case(field_name="secret_str", python_type=SecretStr, unwrapped_type=SecretStr),
    _case(
        field_name="sequence_value",
        python_type=Sequence[str],
        unwrapped_type=Sequence[str],
    ),
    _case(field_name="set_value", python_type=set[str], unwrapped_type=set[str]),
    _case(
        field_name="snowflake_dsn",
        python_type=SnowflakeDsn,
        unwrapped_type=SnowflakeDsn,
    ),
    _case(
        field_name="socket_path",
        python_type=SocketPath,
        unwrapped_type=Path,
    ),
    _case(
        field_name="std_dataclass",
        python_type=SupportedStdDataclass,
        unwrapped_type=SupportedStdDataclass,
        is_dataclass=True,
    ),
    _case(
        field_name="str_enum",
        python_type=SupportedExampleStrEnum,
        unwrapped_type=SupportedExampleStrEnum,
    ),
    _case(field_name="str_value", python_type=str, unwrapped_type=str),
    _case(
        field_name="strict_bool",
        python_type=StrictBool,
        unwrapped_type=bool,
    ),
    _case(
        field_name="strict_bytes",
        python_type=StrictBytes,
        unwrapped_type=bytes,
    ),
    _case(
        field_name="strict_float",
        python_type=StrictFloat,
        unwrapped_type=float,
        is_numeric=True,
    ),
    _case(
        field_name="strict_int",
        python_type=StrictInt,
        unwrapped_type=int,
        is_numeric=True,
    ),
    _case(
        field_name="strict_str",
        python_type=StrictStr,
        unwrapped_type=str,
    ),
    _case(field_name="time_value", python_type=time, unwrapped_type=time),
    _case(
        field_name="timedelta_value",
        python_type=timedelta,
        unwrapped_type=timedelta,
    ),
    _case(
        field_name="tuple_heterogeneous",
        python_type=tuple[str, int],
        unwrapped_type=tuple[str, int],
    ),
    _case(
        field_name="tuple_homogeneous",
        python_type=tuple[str, ...],
        unwrapped_type=tuple[str, ...],
    ),
    _case(
        field_name="type_value",
        python_type=type[str],
        unwrapped_type=type[str],
    ),
    _case(
        field_name="type_var",
        python_type=SupportedTypeVar,
        unwrapped_type=SupportedTypeVar,
    ),
    _case(
        field_name="typed_dict",
        python_type=SupportedExampleTypedDict,
        unwrapped_type=SupportedExampleTypedDict,
    ),
    _case(
        field_name="union_value",
        # Keep typing.Union so registry covers legacy unions; dataclass/PEP 604 forms stay elsewhere.
        python_type=Union[int, str],  # noqa: UP007
        unwrapped_type=Union[int, str],  # noqa: UP007
    ),
    _case(field_name="uuid1", python_type=UUID1, unwrapped_type=UUID),
    _case(field_name="uuid3", python_type=UUID3, unwrapped_type=UUID),
    _case(field_name="uuid4", python_type=UUID4, unwrapped_type=UUID),
    _case(field_name="uuid5", python_type=UUID5, unwrapped_type=UUID),
    _case(field_name="uuid6", python_type=UUID6, unwrapped_type=UUID),
    _case(field_name="uuid7", python_type=UUID7, unwrapped_type=UUID),
    _case(field_name="uuid8", python_type=UUID8, unwrapped_type=UUID),
    _case(field_name="uuid_value", python_type=UUID, unwrapped_type=UUID),
    _case(
        field_name="websocket_url",
        python_type=WebsocketUrl,
        unwrapped_type=WebsocketUrl,
    ),
)

require_unique_supported_type_field_names(
    tuple(case.field_name for case in SUPPORTED_TYPE_CASES),
    registry_name="SUPPORTED_TYPE_CASES",
)

SUPPORTED_STANDARD_TYPE_CASES: Final[tuple[SupportedTypeCase, ...]] = tuple(
    case for case in SUPPORTED_TYPE_CASES if not case.requires_arbitrary
)
SUPPORTED_ARBITRARY_TYPE_CASES: Final[tuple[SupportedTypeCase, ...]] = tuple(
    case for case in SUPPORTED_TYPE_CASES if case.requires_arbitrary
)


class SupportedTypesModel(BaseModel):
    """Model with one field per non-arbitrary SUPPORTED_TYPE_CASES entry.

    When adding a type: append a SupportedTypeCase above, add the matching field here or
    on SupportedTypesModelArbitrary (same name, A-Z order), then extend downstream
    expected-output tables as needed.

    Currently skipped mapping suggestions (not implemented):

    - dict_value / mapping_value / mutable_mapping / ordered_dict as dynamic object
    - import_string as text/string
    - named_tuple as a typed tuple shape
    - none_value omitted from elastic mappings
    - optional_int as number | null in TypeScript
    - root_model inferred from RootModel[T]
    - tuple_heterogeneous as [T1, T2, ...]
    - tuple_homogeneous inferred as T[]
    - typed_dict as object properties / typed object shape
    - union_value as a compatible multi-type mapping / T1 | T2 | ...
    """

    model_config = ConfigDict(
        arbitrary_types_allowed=_COMPLEX_NEEDS_ARBITRARY_TYPES,
        extra="forbid",
        frozen=True,
        strict=True,
    )

    amqp_dsn: AmqpDsn
    any_http_url: AnyHttpUrl
    any_url: AnyUrl
    any_value: Any
    any_websocket_url: AnyWebsocketUrl
    aware_datetime: AwareDatetime
    base64_bytes: Base64Bytes
    base64_str: Base64Str
    base64_url_bytes: Base64UrlBytes
    base64_url_str: Base64UrlStr
    base_model: SupportedNestedModel
    bool_value: bool
    byte_size: ByteSize
    bytes_value: bytes
    clickhouse_dsn: ClickHouseDsn
    cockroach_dsn: CockroachDsn
    complex_value: complex
    conbytes_value: _CONBYTES_VALUE  # type: ignore[valid-type]
    condate_value: _CONDATE_VALUE  # type: ignore[valid-type]
    condecimal_value: _CONDECIMAL_VALUE  # type: ignore[valid-type]
    confloat_value: _CONFLOAT_VALUE  # type: ignore[valid-type]
    confrozenset_value: _CONFROZENSET_VALUE  # type: ignore[valid-type]
    conint_value: _CONINT_VALUE  # type: ignore[valid-type]
    conlist_value: _CONLIST_VALUE  # type: ignore[valid-type]
    conset_value: _CONSET_VALUE  # type: ignore[valid-type]
    constr_value: _CONSTR_VALUE  # type: ignore[valid-type]
    date_value: date
    datetime_value: datetime
    decimal_value: Decimal
    deque_value: deque[str]
    dict_value: dict[str, int]
    directory_path: DirectoryPath
    encoded_bytes: _ENCODED_BYTES_VALUE  # type: ignore[valid-type]
    encoded_str: _ENCODED_STR_VALUE  # type: ignore[valid-type]
    enum_value: SupportedExampleEnum
    file_path: FilePath
    file_url: FileUrl
    finite_float: FiniteFloat
    flag_value: SupportedExampleFlag
    float_value: float
    fraction_value: Fraction
    frozenset_value: frozenset[str]
    ftp_url: FtpUrl
    future_date: FutureDate
    future_datetime: FutureDatetime
    generic_model: SupportedGenericModel[str]
    hashable_value: Hashable
    http_url: HttpUrl
    import_string: _IMPORT_STRING_VALUE  # type: ignore[valid-type]
    int_enum: SupportedExampleIntEnum
    int_flag: SupportedExampleIntFlag
    int_value: int
    ipv4_address: IPv4Address
    ipv4_interface: IPv4Interface
    ipv4_network: IPv4Network
    ipv6_address: IPv6Address
    ipv6_interface: IPv6Interface
    ipv6_network: IPv6Network
    ipv_any_address: IPvAnyAddress
    ipv_any_interface: IPvAnyInterface
    ipv_any_network: IPvAnyNetwork
    iterable_value: Iterable[str]
    json_typed: Json[str]
    kafka_dsn: KafkaDsn
    list_value: list[str]
    literal_value: Literal["active", "closed"]
    mapping_value: Mapping[str, int]
    mariadb_dsn: MariaDBDsn
    mongo_dsn: MongoDsn
    mutable_mapping: MutableMapping[str, int]
    mutable_sequence: MutableSequence[str]
    mysql_dsn: MySQLDsn
    naive_datetime: NaiveDatetime
    named_tuple: SupportedExampleNamedTuple
    nats_dsn: NatsDsn
    negative_float: NegativeFloat
    negative_int: NegativeInt
    new_path: NewPath
    new_type: SupportedNewType
    non_negative_float: NonNegativeFloat
    non_negative_int: NonNegativeInt
    non_positive_float: NonPositiveFloat
    non_positive_int: NonPositiveInt
    none_value: None
    # Keep Optional/Union on the model so runtime hints stay on typing.* forms; dataclass uses PEP 604.
    optional_int: Optional[int]  # noqa: UP045 (intentionally cover legacy Optional)
    ordered_dict: OrderedDict[str, int]
    past_date: PastDate
    past_datetime: PastDatetime
    path_like: os.PathLike[str]
    path_value: Path
    pattern_value: Pattern[str]
    payment_card_number: PaymentCardNumber
    positive_float: PositiveFloat
    positive_int: PositiveInt
    postgres_dsn: PostgresDsn
    pure_path: PurePath
    pydantic_dataclass: SupportedPydanticDataclass
    redis_dsn: RedisDsn
    root_model: RootModel[str]
    secret_bytes: SecretBytes
    secret_generic: Secret[str]
    secret_str: SecretStr
    sequence_value: Sequence[str]
    set_value: set[str]
    snowflake_dsn: SnowflakeDsn
    socket_path: SocketPath
    std_dataclass: SupportedStdDataclass
    str_enum: SupportedExampleStrEnum
    str_value: str
    strict_bool: StrictBool
    strict_bytes: StrictBytes
    strict_float: StrictFloat
    strict_int: StrictInt
    strict_str: StrictStr
    time_value: time
    timedelta_value: timedelta
    tuple_heterogeneous: tuple[str, int]
    tuple_homogeneous: tuple[str, ...]
    type_value: type[str]
    type_var: SupportedTypeVar  # type: ignore[valid-type]
    typed_dict: SupportedExampleTypedDict
    union_value: Union[int, str]  # noqa: UP007
    uuid1: UUID1
    uuid3: UUID3
    uuid4: UUID4
    uuid5: UUID5
    uuid6: UUID6
    uuid7: UUID7
    uuid8: UUID8
    uuid_value: UUID
    websocket_url: WebsocketUrl


class SupportedTypesModelArbitrary(BaseModel):
    """Model with one field per arbitrary-types SUPPORTED_TYPE_CASES entry."""

    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        extra="forbid",
        frozen=True,
        strict=True,
    )

    callable_value: Callable[[int], str]
    custom_class: SupportedCustomClass
    custom_generic: SupportedCustomGeneric[str]


# Representative dataclass field cases (not every Pydantic specialty type). Keep fields on
# SupportedTypesDataclass in lockstep (same names, A-Z).
SUPPORTED_DATACLASS_TYPE_CASES: Final[tuple[SupportedTypeCase, ...]] = (
    _case(field_name="any_value", python_type=Any, unwrapped_type=Any),
    _case(field_name="bool_value", python_type=bool, unwrapped_type=bool),
    _case(field_name="bytes_value", python_type=bytes, unwrapped_type=bytes),
    _case(field_name="complex_value", python_type=complex, unwrapped_type=complex),
    _case(
        field_name="date_value",
        python_type=date,
        unwrapped_type=date,
        is_date=True,
    ),
    _case(
        field_name="datetime_value",
        python_type=datetime,
        unwrapped_type=datetime,
        is_date=True,
    ),
    _case(
        field_name="decimal_value",
        python_type=Decimal,
        unwrapped_type=Decimal,
        is_numeric=True,
    ),
    _case(
        field_name="dict_value",
        python_type=dict[str, int],
        unwrapped_type=dict[str, int],
    ),
    _case(
        field_name="enum_value",
        python_type=SupportedExampleEnum,
        unwrapped_type=SupportedExampleEnum,
    ),
    _case(
        field_name="float_value",
        python_type=float,
        unwrapped_type=float,
        is_numeric=True,
    ),
    _case(
        field_name="frozenset_value",
        python_type=frozenset[str],
        unwrapped_type=frozenset[str],
    ),
    _case(
        field_name="int_enum",
        python_type=SupportedExampleIntEnum,
        unwrapped_type=SupportedExampleIntEnum,
    ),
    _case(
        field_name="int_value",
        python_type=int,
        unwrapped_type=int,
        is_numeric=True,
    ),
    _case(
        field_name="list_value",
        python_type=list[str],
        unwrapped_type=list[str],
    ),
    _case(
        field_name="literal_value",
        python_type=Literal["active", "closed"],
        unwrapped_type=Literal["active", "closed"],
    ),
    _case(
        field_name="nested_dataclass",
        python_type=SupportedStdDataclass,
        unwrapped_type=SupportedStdDataclass,
        is_dataclass=True,
    ),
    _case(
        field_name="nested_model",
        python_type=SupportedNestedModel,
        unwrapped_type=SupportedNestedModel,
        is_pydantic=True,
    ),
    _case(
        field_name="nested_pydantic_dataclass",
        python_type=SupportedPydanticDataclass,
        unwrapped_type=SupportedPydanticDataclass,
        is_dataclass=True,
    ),
    _case(
        field_name="optional_int",
        python_type=int | None,
        unwrapped_type=int,
        is_numeric=True,
        is_optional=True,
    ),
    _case(field_name="path_value", python_type=Path, unwrapped_type=Path),
    _case(field_name="set_value", python_type=set[str], unwrapped_type=set[str]),
    _case(
        field_name="str_enum",
        python_type=SupportedExampleStrEnum,
        unwrapped_type=SupportedExampleStrEnum,
    ),
    _case(field_name="str_value", python_type=str, unwrapped_type=str),
    _case(field_name="uuid_value", python_type=UUID, unwrapped_type=UUID),
)

require_unique_supported_type_field_names(
    tuple(case.field_name for case in SUPPORTED_DATACLASS_TYPE_CASES),
    registry_name="SUPPORTED_DATACLASS_TYPE_CASES",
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
    uuid_value: UUID


def supported_types_model_for_case(case: SupportedTypeCase) -> type[BaseModel]:
    """Return the SupportedTypes* model that owns case.field_name."""
    if case.requires_arbitrary:
        return SupportedTypesModelArbitrary
    return SupportedTypesModel
