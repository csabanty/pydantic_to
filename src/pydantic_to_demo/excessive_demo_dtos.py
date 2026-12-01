"""Excessive e2e edge-case DTOs for pydantic_to_demo generators."""

from __future__ import annotations

import sys
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum, IntEnum
from typing import (
    Annotated,
    Any,
    Literal,
    Optional,
    TypeAlias,
)

from pydantic import (
    AfterValidator,
    AllowInfNan,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Discriminator,
    Field,
    GetCoreSchemaHandler,
    GetPydanticSchema,
    HttpUrl,
    PlainSerializer,
    PlainValidator,
    PrivateAttr,
    SerializeAsAny,
    StringConstraints,
    Tag,
    UrlConstraints,
    WrapSerializer,
    WrapValidator,
    computed_field,
    field_serializer,
)
from pydantic.dataclasses import dataclass as pydantic_dataclass
from pydantic_core import CoreSchema, core_schema

from pydantic_to.type_annotations import PydanticToElasticFlattenedDictField

if sys.version_info >= (3, 11):
    from enum import StrEnum as StrEnum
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
    Ge = Gt = Le = Len = Lt = MaxLen = MinLen = MultipleOf = Predicate = None  # type: ignore[assignment, misc]
    _HAS_ANNOTATED_TYPES = False

# Keep typing.TypeAlias (not PEP 695 `type`) as it can't be parsed the lowest Python versions
ExcessiveDemoAssignmentAlias: TypeAlias = list[str]
ExcessiveDemoIntListAlias: TypeAlias = list[int]


def _excessive_demo_after_validator(value: str) -> str:
    """No-op AfterValidator used only to mark the annotation for coverage."""
    return value


def _excessive_demo_before_validator(value: object) -> object:
    """No-op BeforeValidator used only to mark the annotation for coverage."""
    return value


def _excessive_demo_core_schema(
    _source: type[Any], _handler: GetCoreSchemaHandler
) -> CoreSchema:
    """Build a string core schema for GetPydanticSchema coverage."""
    return core_schema.str_schema()


def _excessive_demo_plain_serializer(value: str) -> str:
    """No-op PlainSerializer used only to mark the annotation for coverage."""
    return value


def _excessive_demo_plain_validator(value: object) -> str:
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


def _excessive_demo_wrap_serializer(value: str, handler: Callable[[str], Any]) -> Any:
    """No-op WrapSerializer used only to mark the annotation for coverage."""
    return handler(value)


def _excessive_demo_wrap_validator(value: object, handler: Callable[[Any], Any]) -> Any:
    """No-op WrapValidator used only to mark the annotation for coverage."""
    return handler(value)


# Prefer annotated-types markers; fall back to Field/AfterValidator when that package is absent.
_AnnotatedStrLen: Any
_AnnotatedStrLenMinMax: Any
_AnnotatedIntBounds: Any
_AnnotatedPredicate: Any
if _HAS_ANNOTATED_TYPES:
    _AnnotatedStrLen = Annotated[str, MinLen(1), MaxLen(32)]
    _AnnotatedStrLenMinMax = Annotated[str, MinLen(1), MaxLen(32), Len(1, 32)]
    _AnnotatedIntBounds = Annotated[
        int,
        Ge(0),
        Gt(-1),
        Le(100),
        Lt(101),
        MultipleOf(5),
    ]
    _AnnotatedPredicate = Annotated[str, Predicate(_excessive_demo_predicate)]
else:
    _AnnotatedStrLen = Annotated[str, Field(min_length=1, max_length=32)]
    _AnnotatedStrLenMinMax = Annotated[str, Field(min_length=1, max_length=32)]
    _AnnotatedIntBounds = Annotated[
        int,
        Field(ge=0, gt=-1, le=100, lt=101, multiple_of=5),
    ]
    _AnnotatedPredicate = Annotated[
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
    """Discriminated-union cat variant for ExcessiveDemoModel."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    kind: Literal["cat"]
    meows: bool


class ExcessiveDemoDogVariant(BaseModel):
    """Discriminated-union dog variant for ExcessiveDemoModel."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    barks: bool
    kind: Literal["dog"]


class ExcessiveDemoIntEnum(IntEnum):
    """User-defined IntEnum covered by ExcessiveDemoModel."""

    HIGH = 2
    LOW = 1


class ExcessiveDemoNestedModel(BaseModel):
    """Nested BaseModel covered by ExcessiveDemoModel nested/list fields."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    flag: bool


class ExcessiveDemoPlainEnum(Enum):
    """User-defined Enum covered by ExcessiveDemoModel."""

    BLUE = "blue"
    RED = "red"


@dataclass(frozen=True, kw_only=True, slots=True)
class ExcessiveDemoNestedStdDataclass:
    """Nested stdlib dataclass fields expanded under ExcessiveDemoStdDataclass."""

    flag: bool
    label: str


@pydantic_dataclass(frozen=True, kw_only=True, slots=True)
class ExcessiveDemoNestedPydanticDataclass:
    """Nested Pydantic dataclass fields expanded under ExcessiveDemoPydanticDataclass."""

    flag: bool
    label: str


@pydantic_dataclass(frozen=True, kw_only=True, slots=True)
class ExcessiveDemoPydanticDataclass:
    """Rich Pydantic dataclass covered as nested object and root model."""

    annotated_str: _AnnotatedStrLen
    literal_status: Literal["active", "closed"]
    nested: ExcessiveDemoNestedPydanticDataclass
    nested_list: list[ExcessiveDemoNestedPydanticDataclass]
    nested_model: ExcessiveDemoNestedModel
    plain_enum: ExcessiveDemoPlainEnum
    required_str: str
    optional_int: int | None = None
    recursive: ExcessiveDemoPydanticDataclass | None = None
    _protected_skipped: str = "protected"


@dataclass(frozen=True, kw_only=True, slots=True)
class ExcessiveDemoStdDataclass:
    """Rich stdlib dataclass covered as nested object, list element, and root model."""

    annotated_str: _AnnotatedStrLen
    literal_status: Literal["active", "closed"]
    nested: ExcessiveDemoNestedStdDataclass
    nested_list: list[ExcessiveDemoNestedStdDataclass]
    nested_model: ExcessiveDemoNestedModel
    plain_enum: ExcessiveDemoPlainEnum
    required_str: str
    optional_int: int | None = None
    recursive: ExcessiveDemoStdDataclass | None = None
    _protected_skipped: str = "protected"


class ExcessiveDemoStrEnum(StrEnum):
    """User-defined StrEnum covered by ExcessiveDemoModel."""

    CLOSED = "closed"
    OPEN = "open"


class ExcessiveDemoTypedDict(TypedDict):
    """TypedDict with Required/NotRequired keys for ExcessiveDemoModel."""

    age: NotRequired[int]
    name: Required[str]


class ExcessiveDemoModel(BaseModel):
    """Excessive e2e edge-case model exercising pydantic_to traversal + conversion.

    Covered by fields on this frozen model (and nested helpers):
    - AfterValidator / BeforeValidator / PlainValidator / WrapValidator
    - AllowInfNan
    - Arbitrary types (ExcessiveDemoArbitraryMappedType custom mapping/serialization)
    - Dataclasses (rich standard + Pydantic dataclasses with nested/list/optional/enum/literal/recursive fields, plus root emission)
    - Default values / default factories / nullable vs required vs defaulted fields
    - Discriminated unions (Field discriminator + Tag/Discriminator)
    - Discriminator / Tag
    - Field(...) constraints, aliases, metadata, defaults, factories, deprecated, exclude
    - FieldSerializer (see serialize_covers_field_serializer_target)
    - ForwardRef-style deferred refs via from __future__ import annotations
    - Frozen fields / JSON schema extras / descriptions/titles/examples
    - Frozen models (this class and nested helpers)
    - Generic / assignment aliases via typing.TypeAlias (ExcessiveDemoIntListAlias, ExcessiveDemoAssignmentAlias)
    - GetPydanticSchema (covers_get_pydantic_schema)
    - Nested collections (list[list[int]])
    - Nested models (ExcessiveDemoNestedModel and list[ExcessiveDemoNestedModel])
    - PlainSerializer / WrapSerializer
    - Recursive models (optional self-reference by class name)
    - Required/NotRequired (via ExcessiveDemoTypedDict; typing 3.11+, typing_extensions, or inheritance fallback)
    - SerializeAsAny[T]
    - Strict validation Field(strict=True)
    - String length/pattern and numeric bounds/multiple_of via Field(...)
    - StringConstraints / UrlConstraints
    - Union with None via typing.Optional and PEP 604 (Optional[str], ExcessiveDemoModel | None, dataclass int | None)
    - Unparameterized types (list, tuple; dict only with Elastic Flattened annotation)
    - User-defined enums (Enum / IntEnum / StrEnum; str Enum stand-in on Python < 3.11)
    - annotated-types: Ge, Gt, Le, Len, Lt, MaxLen, MinLen, MultipleOf, Predicate (Field/AfterValidator fallback when absent)

    Accepted but shallow today (emitted as unknown / enabled:false object; not expanded):
    - Arbitrary custom mapped types collapse to custom_object / unknown
    - Computed fields and private/protected attrs are omitted by default skip rules
    - Discriminated union variants are not expanded into TS interfaces or ES properties
    - Excluded fields still appear in generated schemas/constants
    - Field alias / validation_alias / serialization_alias are not rewritten in outputs
    - Field serializers/validators/constraints do not change emitted type shape
    - TypedDict (+ Required/NotRequired) is not expanded field-by-field

    Not supported (intentionally omitted; generation fails with current pydantic_to):
    - Elasticsearch unmarked dict/Mapping fields (ValueError without Elastic annotation)
    - Nested collections of dict (e.g. list[dict[str, list[int]]]) on Elasticsearch, including list[Annotated[dict[...], PydanticToElasticFlattenedDictField]] (Flattened detection fails on the outer list type_hint today)
    - Self (typing.Self references raise NotImplementedError)
    - TypeAliasType / PEP 695 `type Name = ...` aliases (NotImplementedError)
    - Unresolved ForwardRef / bare string annotations missing from module globals (NameError)
    """

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    covers_after_validator: Annotated[
        str, AfterValidator(_excessive_demo_after_validator)
    ]
    covers_allow_inf_nan: Annotated[float, AllowInfNan(True)]
    covers_arbitrary_mapped_type: ExcessiveDemoArbitraryMappedType
    covers_assignment_type_alias: ExcessiveDemoAssignmentAlias
    covers_before_validator: Annotated[
        int, BeforeValidator(_excessive_demo_before_validator)
    ]
    covers_default_factory: list[str] = Field(default_factory=list)
    covers_default_value: str = "default"
    covers_deprecated_field: str = Field(default="deprecated", deprecated=True)
    covers_discriminated_union: Annotated[
        ExcessiveDemoCatVariant | ExcessiveDemoDogVariant,
        Field(discriminator="kind"),
    ]
    covers_excluded_field: str = Field(default="excluded", exclude=True)
    covers_field_alias: str = Field(
        default="aliased",
        alias="alias_in",
        validation_alias="validation_in",
        serialization_alias="serialization_out",
    )
    covers_field_description: str = Field(
        default="described",
        description="Field description coverage.",
        title="Field Title",
        examples=["example"],
    )
    covers_field_serializer_target: str = "serialize-me"
    covers_frozen_field: str = Field(default="frozen", frozen=True)
    covers_generic_alias: ExcessiveDemoIntListAlias
    covers_ge_gt_le_lt_multiple_of: _AnnotatedIntBounds
    covers_get_pydantic_schema: Annotated[
        str,
        GetPydanticSchema(get_pydantic_core_schema=_excessive_demo_core_schema),
    ]
    covers_json_schema_extra: str = Field(
        default="json-extra",
        json_schema_extra={"excessive_demo": True},
    )
    covers_len_min_max: _AnnotatedStrLenMinMax
    covers_nested_collections: list[list[int]]
    covers_nested_model: ExcessiveDemoNestedModel
    covers_nested_model_list: list[ExcessiveDemoNestedModel]
    covers_numeric_field_constraints: int = Field(ge=0, le=100, multiple_of=5)
    # Keep Optional so excessive demo covers typing.Optional; PEP 604 None-union is covers_union_with_none.
    covers_optional: Optional[str] = None  # noqa: UP045
    covers_plain_enum: ExcessiveDemoPlainEnum
    covers_plain_serializer: Annotated[
        str, PlainSerializer(_excessive_demo_plain_serializer)
    ]
    covers_plain_validator: Annotated[
        str, PlainValidator(_excessive_demo_plain_validator)
    ]
    covers_predicate: _AnnotatedPredicate
    covers_pydantic_dataclass: ExcessiveDemoPydanticDataclass
    covers_recursive_model: ExcessiveDemoModel | None = None
    covers_required_str: str
    covers_serialize_as_any: SerializeAsAny[ExcessiveDemoNestedModel]
    covers_std_dataclass: ExcessiveDemoStdDataclass
    covers_std_dataclass_list: list[ExcessiveDemoStdDataclass]
    covers_strict_field: str = Field(default="strict", strict=True)
    covers_string_constraints: Annotated[
        str,
        StringConstraints(min_length=1, max_length=32, pattern=r"^[a-z]+$"),
    ]
    covers_string_field_constraints: str = Field(
        default="abc",
        min_length=1,
        max_length=32,
        pattern=r"^[a-z]+$",
    )
    covers_tagged_discriminated_union: Annotated[
        Annotated[ExcessiveDemoCatVariant, Tag("cat")]
        | Annotated[ExcessiveDemoDogVariant, Tag("dog")],
        Discriminator("kind"),
    ]
    covers_typed_dict: ExcessiveDemoTypedDict
    covers_union_with_none: str | None = None
    # Bare containers are intentional: this field covers unparameterized dict/list/tuple.
    covers_unparameterized_dict: Annotated[dict, PydanticToElasticFlattenedDictField]  # type: ignore[type-arg]
    covers_unparameterized_list: list  # type: ignore[type-arg]
    covers_unparameterized_tuple: tuple  # type: ignore[type-arg]
    covers_url_constraints: Annotated[
        HttpUrl, UrlConstraints(allowed_schemes=["https"])
    ]
    covers_user_defined_int_enum: ExcessiveDemoIntEnum
    covers_user_defined_str_enum: ExcessiveDemoStrEnum
    covers_wrap_serializer: Annotated[
        str, WrapSerializer(_excessive_demo_wrap_serializer)
    ]
    covers_wrap_validator: Annotated[str, WrapValidator(_excessive_demo_wrap_validator)]

    _covers_protected_skipped: str = "protected"
    __covers_private_skipped: str = PrivateAttr(default="private")

    @computed_field  # type: ignore[prop-decorator]
    @property
    def covers_computed_field_skipped(self) -> str:
        """Computed fields are skipped by default skip_non_model_fields."""
        return self.covers_required_str.upper()

    @field_serializer("covers_field_serializer_target")
    def serialize_covers_field_serializer_target(self, value: str) -> str:
        """FieldSerializer coverage; does not change generated schema shape."""
        return value
