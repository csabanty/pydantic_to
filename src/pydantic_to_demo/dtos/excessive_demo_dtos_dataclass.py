"""Excessive e2e edge-case dataclass DTOs for pydantic_to_demo generators."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import (
    Annotated,
    Literal,
    Optional,
)

from pydantic import (
    AfterValidator,
    AllowInfNan,
    BeforeValidator,
    Discriminator,
    Field,
    GetPydanticSchema,
    HttpUrl,
    PlainSerializer,
    PlainValidator,
    SerializeAsAny,
    StringConstraints,
    Tag,
    UrlConstraints,
    WrapSerializer,
    WrapValidator,
)
from pydantic.dataclasses import dataclass as pydantic_dataclass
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


@pydantic_dataclass(frozen=True, kw_only=True, slots=True)
class ExcessiveDemoPydanticDataclass:
    """Excessive e2e edge-case Pydantic dataclass exercising pydantic_to traversal + conversion."""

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
    covers_recursive_dataclass: Annotated[
        ExcessiveDemoPydanticDataclass | None, SerializedRecursivePyArrowAnnotation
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


@dataclass(frozen=True, kw_only=True, slots=True)
class ExcessiveDemoStdDataclass:
    """Excessive e2e edge-case stdlib dataclass exercising pydantic_to traversal + conversion."""

    covers_after_validator: Annotated[
        str, AfterValidator(excessive_demo_after_validator)
    ]
    covers_allow_inf_nan: Annotated[float, AllowInfNan(True)]
    covers_arbitrary_mapped_type: ExcessiveDemoArbitraryMappedType
    covers_assignment_type_alias: ExcessiveDemoAssignmentAlias
    covers_before_validator: Annotated[
        int, BeforeValidator(excessive_demo_before_validator)
    ]
    covers_default_factory: list[str] = field(default_factory=list)
    covers_default_value: str = "default"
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
    covers_generic_alias: ExcessiveDemoIntListAlias
    covers_ge_gt_le_lt_multiple_of: ExcessiveDemoAnnotatedIntBounds
    covers_get_pydantic_schema: Annotated[
        str,
        GetPydanticSchema(get_pydantic_core_schema=excessive_demo_core_schema),
    ]
    covers_len_min_max: ExcessiveDemoAnnotatedStrLenMinMax
    covers_literal_status: Literal["active", "closed"]
    covers_nested_collections: list[list[int]]
    covers_nested_dict_collections: list[
        list[Annotated[dict[str, list[int]], PtElasticFlattenedDictField]]
    ]
    covers_nested_model: ExcessiveDemoNestedModel
    covers_nested_model_list: list[ExcessiveDemoNestedModel]
    covers_nested_model_set: set[ExcessiveDemoNestedModel]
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
    covers_recursive_dataclass: Annotated[
        ExcessiveDemoStdDataclass | None, SerializedRecursivePyArrowAnnotation
    ] = None
    covers_required_str: str
    covers_self_children: list[
        Annotated[Self, SerializedRecursivePyArrowAnnotation]
    ] = field(default_factory=list)
    covers_self_parent: Annotated[Self | None, SerializedRecursivePyArrowAnnotation] = (
        None
    )
    covers_serialize_as_any: SerializeAsAny[ExcessiveDemoNestedModel]
    covers_std_dataclass: ExcessiveDemoNestedStdDataclass
    covers_std_dataclass_list: list[ExcessiveDemoNestedStdDataclass]
    covers_string_constraints: Annotated[
        str,
        StringConstraints(min_length=1, max_length=32, pattern=r"^[a-z]+$"),
    ]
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
