"""Excessive e2e edge-case Pydantic BaseModel DTO for pydantic_to_demo generators."""

from __future__ import annotations

from typing import (
    Annotated,
    Literal,
    Optional,
)

from pydantic import (
    AfterValidator,
    AllowInfNan,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Discriminator,
    Field,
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
from typing_extensions import Self

from pydantic_to.pt_custom_annotations import PtElasticFlattenedDictField
from pydantic_to_demo.dtos.all_annotations_demo_dtos_pyarrow import (
    SerializedRecursivePyArrowAnnotation,
)
from pydantic_to_demo.dtos.excessive_demo_dtos import (
    ExcessiveDemoAnnotatedIntBounds,
    ExcessiveDemoAnnotatedPredicate,
    ExcessiveDemoAnnotatedStrLenMinMax,
    ExcessiveDemoArbitraryMappedType,
    ExcessiveDemoAssignmentAlias,
    ExcessiveDemoCatVariant,
    ExcessiveDemoDogVariant,
    ExcessiveDemoIntEnum,
    ExcessiveDemoIntListAlias,
    ExcessiveDemoNestedModel,
    ExcessiveDemoNestedPydanticDataclass,
    ExcessiveDemoNestedStdDataclass,
    ExcessiveDemoNestedTypedDict,
    ExcessiveDemoPlainEnum,
    ExcessiveDemoScoreMap,
    ExcessiveDemoStrEnum,
    ExcessiveDemoUserId,
    excessive_demo_after_validator,
    excessive_demo_before_validator,
    excessive_demo_core_schema,
    excessive_demo_plain_serializer,
    excessive_demo_plain_validator,
    excessive_demo_wrap_serializer,
    excessive_demo_wrap_validator,
)


class ExcessiveDemoModel(BaseModel):
    """Excessive e2e edge-case Pydantic model exercising pydantic_to traversal + conversion.

    Covered by fields on this frozen model (and nested helpers):
    - AfterValidator / BeforeValidator / PlainValidator / WrapValidator
    - AllowInfNan
    - Computed fields (serialized property return types)
    - Nested dataclasses (stdlib + Pydantic dataclasses and list elements)
    - Default values / default factories / nullable vs required vs defaulted fields
    - Discriminated unions (Field discriminator + Tag/Discriminator, including list elements and variant expansion)
    - Discriminator / Tag
    - Field(...) constraints, aliases, metadata, defaults, factories, deprecated, exclude
    - FieldSerializer (see serialize_covers_field_serializer_target)
    - ForwardRef-style deferred refs via from __future__ import annotations
    - Frozen fields / JSON schema extras / descriptions/titles/examples
    - Frozen models (this class and nested helpers)
    - Generic / assignment aliases via typing.TypeAlias (ExcessiveDemoIntListAlias, ExcessiveDemoAssignmentAlias)
    - GetPydanticSchema (covers_get_pydantic_schema)
    - Nested collections (list[list[int]] and lists of explicitly marked flattened dictionaries)
    - Nested models (ExcessiveDemoNestedModel and its list/set collections)
    - PlainSerializer / WrapSerializer
    - Recursive models (optional self-reference by class name)
    - Self references (nullable parents and lists of children)
    - SerializeAsAny[T]
    - Strict validation Field(strict=True)
    - String length/pattern and numeric bounds/multiple_of via Field(...)
    - StringConstraints / UrlConstraints
    - TypeAliasType / PEP 695 aliases (constrained string and score mapping)
    - Nested TypedDict field expansion, list elements, and Required/NotRequired key presence
    - Union with None via typing.Optional and PEP 604 (Optional[str], ExcessiveDemoModel | None)
    - Unparameterized types (list, tuple; dict only with Elastic Flattened annotation)
    - User-defined enums (Enum / IntEnum / StrEnum; str Enum stand-in on Python < 3.11)
    - annotated-types: Ge, Gt, Le, Len, Lt, MaxLen, MinLen, MultipleOf, Predicate (Field/AfterValidator fallback when absent)

    Accepted but Shallow Today:
    - Arbitrary custom classes collapse to custom_object / unknown; Pydantic serializers do not define a portable schema
    - Excluded fields still appear in generated schemas/constants
    - Field alias / validation_alias / serialization_alias are not rewritten in outputs
    - Field serializers/validators/constraints do not change emitted type shape
    - Private/protected attrs are omitted by default skip rules

    Not Supported (intentionally omitted; generation fails with current pydantic_to):
    - Custom type handlers for plain Python classes are intentionally omitted: it pollutes the config/API/code for a non-standard case
    - Elasticsearch unmarked dict/Mapping fields (ValueError without Elastic annotation)
    - Elasticsearch union variants with incompatible mappings at the same field path (ValueError)
    - Unresolved ForwardRef / bare string annotations missing from module globals (NameError)
    """

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    covers_after_validator: Annotated[
        str, AfterValidator(excessive_demo_after_validator)
    ]
    covers_allow_inf_nan: Annotated[float, AllowInfNan(True)]
    covers_arbitrary_mapped_type: ExcessiveDemoArbitraryMappedType
    covers_assignment_type_alias: ExcessiveDemoAssignmentAlias
    covers_before_validator: Annotated[
        int, BeforeValidator(excessive_demo_before_validator)
    ]
    covers_default_factory: list[str] = Field(default_factory=list)
    covers_default_value: str = "default"
    covers_deprecated_field: str = Field(default="deprecated", deprecated=True)
    covers_discriminated_union: Annotated[
        ExcessiveDemoCatVariant | ExcessiveDemoDogVariant,
        Field(discriminator="kind"),
    ]
    covers_discriminated_union_list: list[
        Annotated[
            ExcessiveDemoCatVariant | ExcessiveDemoDogVariant,
            Field(discriminator="kind"),
        ]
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
    covers_ge_gt_le_lt_multiple_of: ExcessiveDemoAnnotatedIntBounds
    covers_get_pydantic_schema: Annotated[
        str,
        GetPydanticSchema(get_pydantic_core_schema=excessive_demo_core_schema),
    ]
    covers_json_schema_extra: str = Field(
        default="json-extra",
        json_schema_extra={"excessive_demo": True},
    )
    covers_len_min_max: ExcessiveDemoAnnotatedStrLenMinMax
    covers_literal_status: Literal["active", "closed"]
    covers_nested_collections: list[list[int]]
    covers_nested_dict_collections: list[
        list[Annotated[dict[str, list[int]], PtElasticFlattenedDictField]]
    ]
    covers_nested_model: ExcessiveDemoNestedModel
    covers_nested_model_list: list[ExcessiveDemoNestedModel]
    covers_nested_model_set: set[ExcessiveDemoNestedModel]
    covers_numeric_field_constraints: int = Field(ge=0, le=100, multiple_of=5)
    covers_optional: Optional[str] = None  # noqa: UP045 - keep Optional so excessive demo covers typing.Optional; PEP 604 None-union is covers_union_with_none
    covers_plain_enum: ExcessiveDemoPlainEnum
    covers_plain_serializer: Annotated[
        str, PlainSerializer(excessive_demo_plain_serializer)
    ]
    covers_plain_validator: Annotated[
        str, PlainValidator(excessive_demo_plain_validator)
    ]
    covers_predicate: ExcessiveDemoAnnotatedPredicate
    covers_pydantic_dataclass: ExcessiveDemoNestedPydanticDataclass
    covers_pydantic_dataclass_list: list[ExcessiveDemoNestedPydanticDataclass]
    covers_recursive_model: Annotated[
        ExcessiveDemoModel | None, SerializedRecursivePyArrowAnnotation
    ] = None
    covers_required_str: str
    covers_self_children: list[
        Annotated[Self, SerializedRecursivePyArrowAnnotation]
    ] = Field(default_factory=list)
    covers_self_parent: Annotated[Self | None, SerializedRecursivePyArrowAnnotation] = (
        None
    )
    covers_serialize_as_any: SerializeAsAny[ExcessiveDemoNestedModel]
    covers_std_dataclass: ExcessiveDemoNestedStdDataclass
    covers_std_dataclass_list: list[ExcessiveDemoNestedStdDataclass]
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
    covers_type_alias_mapping: Annotated[
        ExcessiveDemoScoreMap, PtElasticFlattenedDictField
    ]
    covers_type_alias_str: ExcessiveDemoUserId
    covers_typed_dict: ExcessiveDemoNestedTypedDict
    covers_typed_dict_list: list[ExcessiveDemoNestedTypedDict]
    covers_union_with_none: str | None = None
    covers_unparameterized_dict: Annotated[dict, PtElasticFlattenedDictField]  # type: ignore[type-arg]  # intentional bare container to cover unparameterized dict/list/tuple
    covers_unparameterized_list: list  # type: ignore[type-arg]  # intentional bare container to cover unparameterized dict/list/tuple
    covers_unparameterized_tuple: tuple  # type: ignore[type-arg]  # intentional bare container to cover unparameterized dict/list/tuple
    covers_url_constraints: Annotated[
        HttpUrl, UrlConstraints(allowed_schemes=["https"])
    ]
    covers_user_defined_int_enum: ExcessiveDemoIntEnum
    covers_user_defined_str_enum: ExcessiveDemoStrEnum
    covers_wrap_serializer: Annotated[
        str, WrapSerializer(excessive_demo_wrap_serializer)
    ]
    covers_wrap_validator: Annotated[str, WrapValidator(excessive_demo_wrap_validator)]

    _covers_protected_skipped: str = "protected"
    __covers_private_skipped: str = PrivateAttr(default="private")

    @computed_field  # type: ignore[prop-decorator]  # mypy does not support Pydantic computed_field over properties
    @property
    def covers_computed_field(self) -> str:
        """Expose a derived string in serialized schemas and field constants."""
        return self.covers_required_str.upper()

    @computed_field  # type: ignore[prop-decorator]  # mypy does not support Pydantic computed_field over properties
    @property
    def covers_computed_int(self) -> int:
        """Expose the required string's length as a computed integer."""
        return len(self.covers_required_str)

    @field_serializer("covers_field_serializer_target")
    def serialize_covers_field_serializer_target(self, value: str) -> str:
        """FieldSerializer coverage; does not change generated schema shape."""
        return value
