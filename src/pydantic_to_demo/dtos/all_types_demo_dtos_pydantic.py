"""All-types Pydantic BaseModel demo DTOs covering every type in the supported-type catalog."""

from __future__ import annotations

import os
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
from datetime import date, datetime, time, timedelta
from decimal import Decimal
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
from typing import (
    Annotated,
    Any,
    Literal,
    Optional,
    Union,
)
from uuid import UUID

from pydantic import (
    UUID1,
    UUID3,
    UUID4,
    UUID5,
    UUID6,
    UUID7,
    UUID8,
    AmqpDsn,
    AnyHttpUrl,
    AnyUrl,
    AnyWebsocketUrl,
    AwareDatetime,
    Base64Bytes,
    Base64Str,
    Base64UrlBytes,
    Base64UrlStr,
    BaseModel,
    ByteSize,
    ClickHouseDsn,
    CockroachDsn,
    ConfigDict,
    DirectoryPath,
    Field,
    FilePath,
    FileUrl,
    FiniteFloat,
    FtpUrl,
    FutureDate,
    FutureDatetime,
    HttpUrl,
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
    SnowflakeDsn,
    SocketPath,
    StrictBool,
    StrictBytes,
    StrictFloat,
    StrictInt,
    StrictStr,
    WebsocketUrl,
    computed_field,
)

from pydantic_to.pt_custom_annotations import PtElasticFlattenedDictField
from pydantic_to_demo.dtos.all_types_demo_dtos import (
    ALL_TYPES_CONBYTES_VALUE,
    ALL_TYPES_CONDATE_VALUE,
    ALL_TYPES_CONDECIMAL_VALUE,
    ALL_TYPES_CONFLOAT_VALUE,
    ALL_TYPES_CONFROZENSET_VALUE,
    ALL_TYPES_CONINT_VALUE,
    ALL_TYPES_CONLIST_VALUE,
    ALL_TYPES_CONSET_VALUE,
    ALL_TYPES_CONSTR_VALUE,
    ALL_TYPES_ENCODED_BYTES_VALUE,
    ALL_TYPES_ENCODED_STR_VALUE,
    ALL_TYPES_IMPORT_STRING_VALUE,
    AllTypesDemoCatVariant,
    AllTypesDemoCustomClass,
    AllTypesDemoCustomGeneric,
    AllTypesDemoDogVariant,
    AllTypesDemoExampleEnum,
    AllTypesDemoExampleFlag,
    AllTypesDemoExampleIntEnum,
    AllTypesDemoExampleIntFlag,
    AllTypesDemoExampleNamedTuple,
    AllTypesDemoExampleStrEnum,
    AllTypesDemoExampleTypedDict,
    AllTypesDemoExampleTypedDictOptional,
    AllTypesDemoGenericModel,
    AllTypesDemoInheritedTypedDict,
    AllTypesDemoNestedModel,
    AllTypesDemoNewType,
    AllTypesDemoPydanticDataclass,
    AllTypesDemoScoreMap,
    AllTypesDemoSelfModel,
    AllTypesDemoStdDataclass,
    AllTypesDemoTypeVar,
    AllTypesDemoUserId,
)


class AllTypesDemoModel(BaseModel):
    """Pydantic model with one field per non-arbitrary supported type."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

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
    base_model: AllTypesDemoNestedModel
    bool_value: bool
    byte_size: ByteSize
    bytes_value: bytes
    clickhouse_dsn: ClickHouseDsn
    cockroach_dsn: CockroachDsn
    complex_value: complex
    conbytes_value: ALL_TYPES_CONBYTES_VALUE  # type: ignore[valid-type]  # runtime-constructed Pydantic constrained/encoded type
    condate_value: ALL_TYPES_CONDATE_VALUE  # type: ignore[valid-type]  # runtime-constructed Pydantic constrained/encoded type
    condecimal_value: ALL_TYPES_CONDECIMAL_VALUE  # type: ignore[valid-type]  # runtime-constructed Pydantic constrained/encoded type
    confloat_value: ALL_TYPES_CONFLOAT_VALUE  # type: ignore[valid-type]  # runtime-constructed Pydantic constrained/encoded type
    confrozenset_value: ALL_TYPES_CONFROZENSET_VALUE  # type: ignore[valid-type]  # runtime-constructed Pydantic constrained/encoded type
    conint_value: ALL_TYPES_CONINT_VALUE  # type: ignore[valid-type]  # runtime-constructed Pydantic constrained/encoded type
    conlist_value: ALL_TYPES_CONLIST_VALUE  # type: ignore[valid-type]  # runtime-constructed Pydantic constrained/encoded type
    conset_value: ALL_TYPES_CONSET_VALUE  # type: ignore[valid-type]  # runtime-constructed Pydantic constrained/encoded type
    constr_value: ALL_TYPES_CONSTR_VALUE  # type: ignore[valid-type]  # runtime-constructed Pydantic constrained/encoded type
    date_value: date
    datetime_value: datetime
    decimal_value: Decimal
    deque_value: deque[str]
    dict_value: Annotated[dict[str, int], PtElasticFlattenedDictField]
    directory_path: DirectoryPath
    discriminated_union: Annotated[
        AllTypesDemoCatVariant | AllTypesDemoDogVariant, Field(discriminator="kind")
    ]
    encoded_bytes: ALL_TYPES_ENCODED_BYTES_VALUE  # type: ignore[valid-type]  # runtime-constructed Pydantic constrained/encoded type
    encoded_str: ALL_TYPES_ENCODED_STR_VALUE  # type: ignore[valid-type]  # runtime-constructed Pydantic constrained/encoded type
    enum_value: AllTypesDemoExampleEnum
    file_path: FilePath
    file_url: FileUrl
    finite_float: FiniteFloat
    flag_value: AllTypesDemoExampleFlag
    float_value: float
    fraction_value: Fraction
    frozenset_value: frozenset[str]
    ftp_url: FtpUrl
    future_date: FutureDate
    future_datetime: FutureDatetime
    generic_model: AllTypesDemoGenericModel[str]
    hashable_value: Hashable
    http_url: HttpUrl
    import_string: ALL_TYPES_IMPORT_STRING_VALUE  # type: ignore[valid-type]  # runtime-constructed Pydantic constrained/encoded type
    int_enum: AllTypesDemoExampleIntEnum
    int_flag: AllTypesDemoExampleIntFlag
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
    mapping_value: Annotated[Mapping[str, int], PtElasticFlattenedDictField]
    mariadb_dsn: MariaDBDsn
    mongo_dsn: MongoDsn
    mutable_mapping: Annotated[MutableMapping[str, int], PtElasticFlattenedDictField]
    mutable_sequence: MutableSequence[str]
    mysql_dsn: MySQLDsn
    naive_datetime: NaiveDatetime
    named_tuple: AllTypesDemoExampleNamedTuple
    nats_dsn: NatsDsn
    negative_float: NegativeFloat
    negative_int: NegativeInt
    nested_dict_list: list[
        list[Annotated[dict[str, list[int]], PtElasticFlattenedDictField]]
    ]
    new_path: NewPath
    new_type: AllTypesDemoNewType
    non_negative_float: NonNegativeFloat
    non_negative_int: NonNegativeInt
    non_positive_float: NonPositiveFloat
    non_positive_int: NonPositiveInt
    none_value: None
    # Keep Optional/Union on the model so runtime hints stay on typing.* forms; dataclass uses PEP 604.
    optional_int: Optional[int]  # noqa: UP045 - intentionally cover legacy Optional
    ordered_dict: Annotated[OrderedDict[str, int], PtElasticFlattenedDictField]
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
    pydantic_dataclass: AllTypesDemoPydanticDataclass
    redis_dsn: RedisDsn
    root_model: RootModel[str]
    secret_bytes: SecretBytes
    secret_generic: Secret[str]
    secret_str: SecretStr
    self_model: AllTypesDemoSelfModel
    sequence_value: Sequence[str]
    set_value: set[str]
    snowflake_dsn: SnowflakeDsn
    socket_path: SocketPath
    std_dataclass: AllTypesDemoStdDataclass
    str_enum: AllTypesDemoExampleStrEnum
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
    type_alias_mapping: Annotated[AllTypesDemoScoreMap, PtElasticFlattenedDictField]
    type_alias_str: AllTypesDemoUserId
    type_value: type[str]
    type_var: AllTypesDemoTypeVar  # type: ignore[valid-type]  # intentional bare TypeVar field for type-converter coverage
    typed_dict: AllTypesDemoExampleTypedDict
    typed_dict_annotated: Annotated[AllTypesDemoExampleTypedDict | None, "typed-dict"]
    typed_dict_inherited: AllTypesDemoInheritedTypedDict
    typed_dict_list: list[AllTypesDemoExampleTypedDict]
    typed_dict_optional: AllTypesDemoExampleTypedDictOptional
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
    union_value: Union[int, str]  # noqa: UP007 - keep legacy Union syntax alongside modern unions
    union_wrapped: Annotated[int | float | None, "choices"]
    uuid1: UUID1
    uuid3: UUID3
    uuid4: UUID4
    uuid5: UUID5
    uuid6: UUID6
    uuid7: UUID7
    uuid8: UUID8
    uuid_value: UUID
    websocket_url: WebsocketUrl

    @computed_field  # type: ignore[prop-decorator]  # mypy does not support Pydantic computed_field over properties
    @property
    def computed_int(self) -> int:
        """Expose a serialized integer without adding a validation input field."""
        return 42

    @computed_field  # type: ignore[prop-decorator]  # mypy does not support Pydantic computed_field over properties
    @property
    def computed_str(self) -> str:
        """Expose a serialized string without adding a validation input field."""
        return "computed"


class AllTypesDemoModelArbitrary(BaseModel):
    """Pydantic model with one field per arbitrary-types supported type."""

    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        extra="forbid",
        frozen=True,
        strict=True,
    )

    callable_value: Callable[[int], str]
    custom_class: AllTypesDemoCustomClass
    custom_generic: AllTypesDemoCustomGeneric[str]
