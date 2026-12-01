"""Factories for pydantic_to test fixtures."""

from __future__ import annotations

import sys
from collections.abc import Callable, Mapping
from contextlib import AbstractContextManager, nullcontext
from dataclasses import InitVar, dataclass
from enum import Enum
from typing import Annotated, Any, ClassVar, TypeVar

if sys.version_info >= (3, 11):
    from enum import StrEnum
else:

    class StrEnum(str, Enum):
        """Minimal StrEnum stand-in for Python < 3.11."""


from pydantic import BaseModel, ConfigDict

from pydantic_to import (
    PydanticToConstantsFileConfig,
    PydanticToElasticConfig,
    PydanticToFieldsConfig,
    PydanticToFileConfig,
    PydanticToRunner,
)
from pydantic_to.dtos.internal_dtos import PtTraversedField, PtType
from pydantic_to.dtos.pt_config import PtModelOrEnum
from pydantic_to.dtos.pt_config_constants import PtConstantsNameTransformOverrideFunc
from pydantic_to.dtos.pt_config_fields import PtFieldSupplementFunc
from pydantic_to.output_generators import (
    ConstantsFileGeneratorElastic,
    ConstantsFileGeneratorTypescript,
    SchemasFileGeneratorElastic,
    SchemasFileGeneratorTypescript,
)
from pydantic_to.output_generators.pt_jinja import PtJinja
from pydantic_to.output_writers import OutputWriterElastic, OutputWriterTypescript
from pydantic_to.pydantic_model_traverser import PydanticModelTraverser
from pydantic_to.type_annotations import PydanticToElasticAnnotation
from pydantic_to.type_converters.base_type_converter import BaseTypeConverter
from pydantic_to.type_converters.type_converter_elastic import TypeConverterElastic
from pydantic_to.type_converters.type_converter_typescript import (
    TypeConverterTypescript,
)
from pydantic_to_fixtures.pt_supported_type_cases import (
    PtSupportedTypesDataclass,
    PtSupportedTypesModel,
    PtSupportedTypesModelArbitrary,
)
from typing_utils import (
    get_list_element_type,
    get_mapping_key_type,
    get_mapping_value_type,
    get_set_element_type,
)


class FakeTypeConverterForTests(BaseTypeConverter[str]):
    """Concrete BaseTypeConverter with distinct fake strings for dispatch tests."""

    def _convert_any_type_hint(
        self, type_hint: object, config: PydanticToFileConfig
    ) -> str:
        """Return a fake any marker string for dispatch tests."""
        return "fake-any"

    def _convert_bool_type_hint(
        self, type_hint: object, config: PydanticToFileConfig
    ) -> str:
        """Return a fake bool marker string for dispatch tests."""
        return "fake-bool"

    def _convert_bytes_type_hint(
        self, type_hint: object, config: PydanticToFileConfig
    ) -> str:
        """Return a fake bytes marker string for dispatch tests."""
        return "fake-bytes"

    def _convert_callable_type_hint(
        self, type_hint: object, config: PydanticToFileConfig
    ) -> str:
        """Return a fake callable marker string for dispatch tests."""
        return "fake-callable"

    def _convert_complex_type_hint(
        self, type_hint: object, config: PydanticToFileConfig
    ) -> str:
        """Return a fake complex marker string for dispatch tests."""
        return "fake-complex"

    def _convert_custom_object_type_hint(
        self, type_hint: object, config: PydanticToFileConfig
    ) -> str:
        """Return a fake custom-object marker string for dispatch tests."""
        return "fake-custom-object"

    def _convert_date_type_hint(
        self, type_hint: object, config: PydanticToFileConfig
    ) -> str:
        """Return a fake date marker string for dispatch tests."""
        return "fake-date"

    def _convert_datetime_type_hint(
        self, type_hint: object, config: PydanticToFileConfig
    ) -> str:
        """Return a fake datetime marker string for dispatch tests."""
        return "fake-datetime"

    def _convert_decimal_type_hint(
        self, type_hint: object, config: PydanticToFileConfig
    ) -> str:
        """Return a fake decimal marker string for dispatch tests."""
        return "fake-decimal"

    def _convert_dict_type_hint(
        self, type_hint: object, config: PydanticToFileConfig
    ) -> str:
        """Return a fake dict marker string for structured-dispatch tests."""
        return (
            f"fake-dict[{self.convert_type_hint(get_mapping_key_type(type_hint), config)}, "
            f"{self.convert_type_hint(get_mapping_value_type(type_hint), config)}]"
        )

    def _convert_enum_type_hint(
        self, type_hint: object, config: PydanticToFileConfig
    ) -> str:
        """Return a fake enum marker string for dispatch tests."""
        return "fake-enum"

    def _convert_float_type_hint(
        self, type_hint: object, config: PydanticToFileConfig
    ) -> str:
        """Return a fake float marker string for dispatch tests."""
        return "fake-float"

    def _convert_int_type_hint(
        self, type_hint: object, config: PydanticToFileConfig
    ) -> str:
        """Return a fake int marker string for dispatch tests."""
        return "fake-int"

    def _convert_ip_type_hint(
        self, type_hint: object, config: PydanticToFileConfig
    ) -> str:
        """Return a fake IP marker string for dispatch tests."""
        return "fake-ip"

    def _convert_ip_range_type_hint(
        self, type_hint: object, config: PydanticToFileConfig
    ) -> str:
        """Return a fake IP range marker string for dispatch tests."""
        return "fake-ip-range"

    def _convert_list_type_hint(
        self, type_hint: object, config: PydanticToFileConfig
    ) -> str:
        """Return a fake list marker string for structured-dispatch tests."""
        return f"fake-list[{self.convert_type_hint(get_list_element_type(type_hint), config)}]"

    def _convert_literal_type_hint(
        self, type_hint: object, config: PydanticToFileConfig
    ) -> str:
        """Return a fake literal marker string for dispatch tests."""
        return "fake-literal"

    def _convert_none_type_hint(
        self, type_hint: object, config: PydanticToFileConfig
    ) -> str:
        """Return a fake null marker string for dispatch tests."""
        return "fake-none"

    def _convert_pydantic_model_type_hint(
        self, type_hint: object, config: PydanticToFileConfig
    ) -> str:
        """Return a fake model marker string for structured-dispatch tests."""
        return f"fake-model[{self._model_class_from_type_hint(type_hint).__name__}]"

    def _convert_set_type_hint(
        self, type_hint: object, config: PydanticToFileConfig
    ) -> str:
        """Return a fake set marker string for structured-dispatch tests."""
        return f"fake-set[{self.convert_type_hint(get_set_element_type(type_hint), config)}]"

    def _convert_str_type_hint(
        self, type_hint: object, config: PydanticToFileConfig
    ) -> str:
        """Return a fake str marker string for dispatch tests."""
        return "fake-str"

    def _convert_str_secret_type_hint(
        self, type_hint: object, config: PydanticToFileConfig
    ) -> str:
        """Return a fake secret marker string for dispatch tests."""
        return "fake-secret-str"

    def _convert_url_type_hint(
        self, type_hint: object, config: PydanticToFileConfig
    ) -> str:
        """Return a fake url marker string for dispatch tests."""
        return "fake-url"


class PtCustomElasticMapAnnotation(PydanticToElasticAnnotation):
    """Custom consumer-defined Elastic annotation used by extension tests."""

    python_type = Mapping

    @classmethod
    def get_dynamic_templates(
        cls, field_name: str, field_path: str
    ) -> tuple[dict[str, Any], ...]:
        """Return a keyword dynamic template for values below the field."""
        return (
            {
                f"{field_name}_keyword": {
                    "mapping": {"type": "keyword"},
                    "path_match": f"{field_path}.*",
                }
            },
        )

    @classmethod
    def get_mapping(cls, type_hint: object) -> dict[str, Any]:
        """Return the custom field mapping."""
        return {"dynamic": "strict", "type": "object"}


class PtCustomElasticMapExampleModel(BaseModel):
    """Model carrying a consumer-defined Elastic annotation."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    custom_values: Annotated[Mapping[str, str], PtCustomElasticMapAnnotation]


@dataclass(frozen=True, kw_only=True, slots=True)
class PtExampleDataclass:
    """Minimal stdlib dataclass for pydantic_to root/nested fixture factories."""

    value: str


class PtExampleModel(BaseModel):
    """Minimal Pydantic model for pydantic_to fixture factories."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    value: str


class PtExampleStatusEnum(StrEnum):
    """String Enum with a protected member for constants skip tests."""

    ACTIVE = "active"
    CLOSED = "closed"
    _INTERNAL = "internal"


@dataclass(frozen=True, kw_only=True, slots=True)
class PtNestedExampleDataclass:
    """Nested dataclass used by dataclass traversal fixtures."""

    flag: bool


class PtNestedExampleModel(BaseModel):
    """Nested model used by richer pydantic_to traversal fixtures."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    flag: bool


@dataclass(frozen=True, kw_only=True, slots=True)
class PtSelfReferencingExampleDataclass:
    """Dataclass that nests itself for cycle-guard traversal tests."""

    value: str
    nested: PtSelfReferencingExampleDataclass | None = None


class PtSelfReferencingExampleModel(BaseModel):
    """Model that nests itself for cycle-guard traversal tests."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    nested: PtSelfReferencingExampleModel | None = None
    value: str


@dataclass(frozen=True, kw_only=True, slots=True)
class PtSkipFieldsExampleDataclass:
    """Dataclass with public, protected, ClassVar, and InitVar names for skip tests."""

    public_value: str
    class_var_value: ClassVar[str] = "class"
    init_var_value: InitVar[str] = "init"
    _protected_value: str = "protected"


class PtSkipFieldsExampleModel(BaseModel):
    """Model with public and protected names for should_skip_field tests."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    public_value: str
    _protected_value: str = "protected"


class PtTraversalDataclassOwnerExampleModel(BaseModel):
    """Model owning nested/list dataclass fields for traversal tests."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    nested: PtNestedExampleDataclass
    nested_list: list[PtNestedExampleDataclass]
    value: str


class PtTraversalExampleModel(BaseModel):
    """Model with nested/optional/list fields for traversal tests."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    count: int | None = None
    nested: PtNestedExampleModel
    tags: list[str]
    value: str


class PtUnmarkedDictExampleModel(BaseModel):
    """Model with an unmarked dict field for Elastic converter error tests."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    scores: dict[str, float]


# Keep typing.TypeVar (not PEP 695 type params) for Python 3.10+ library support.
_TFixture = TypeVar("_TFixture")


def _yield_fixture_unpatched(
    factory: Callable[[], _TFixture],
) -> AbstractContextManager[_TFixture]:
    """Context manager with no teardown for simple stateless factories."""
    return nullcontext(factory())


class TestBaseTypeConverterFactory:
    """Factory for FakeTypeConverterForTests instances used in base converter tests."""

    @classmethod
    def yield_fixture_unpatched(
        cls,
    ) -> AbstractContextManager[FakeTypeConverterForTests]:
        """Yield a concrete BaseTypeConverter stub."""
        return _yield_fixture_unpatched(FakeTypeConverterForTests)


class TestPtTraversedFieldFactory:
    """Factory for PtTraversedField instances used in tests."""

    @classmethod
    def build(
        cls,
        *,
        field_name: str,
        field_path: str,
        model_name: str,
        pt_type: PtType,
        type_hint: object,
        nested_model_name: str | None = None,
        optional: bool = False,
    ) -> PtTraversedField:
        """Build a PtTraversedField with explicit path, PtType, and type hint."""
        return PtTraversedField(
            field_name=field_name,
            field_path=field_path,
            model_name=model_name,
            nested_model_name=nested_model_name,
            optional=optional,
            pt_type=pt_type,
            type_hint=type_hint,
        )


class TestPydanticModelTraverserFactory:
    """Factory for PydanticModelTraverser instances used in tests."""

    @classmethod
    def yield_fixture_unpatched(
        cls,
    ) -> AbstractContextManager[PydanticModelTraverser]:
        """Yield a PydanticModelTraverser instance."""
        return _yield_fixture_unpatched(PydanticModelTraverser)


class TestPydanticToConstantsFileConfigFactory:
    """Factory for PydanticToConstantsFileConfig instances used in tests."""

    @classmethod
    def build(
        cls,
        *,
        line_length: int = 88,
        name_transform_override_func: PtConstantsNameTransformOverrideFunc
        | None = None,
    ) -> PydanticToConstantsFileConfig:
        """Build a PydanticToConstantsFileConfig with optional override."""
        if name_transform_override_func is None:
            return PydanticToConstantsFileConfig(line_length=line_length)

        return PydanticToConstantsFileConfig(
            line_length=line_length,
            name_transform_override_func=name_transform_override_func,
        )


class TestPydanticToFieldsConfigFactory:
    """Factory for PydanticToFieldsConfig instances used in tests."""

    @classmethod
    def build(
        cls,
        *,
        field_supplement_func: PtFieldSupplementFunc | None = None,
        skip_dunder_vars: bool = True,
        skip_non_model_fields: bool = True,
        skip_private_vars: bool = True,
        skip_protected_vars: bool = True,
    ) -> PydanticToFieldsConfig:
        """Build a PydanticToFieldsConfig with optional skip-flag overrides."""
        return PydanticToFieldsConfig(
            field_supplement_func=field_supplement_func,
            skip_dunder_vars=skip_dunder_vars,
            skip_non_model_fields=skip_non_model_fields,
            skip_private_vars=skip_private_vars,
            skip_protected_vars=skip_protected_vars,
        )


class TestPydanticToFileConfigFactory:
    """Factory for PydanticToFileConfig instances used in tests."""

    @classmethod
    def build(
        cls,
        *,
        file_name: str = "example",
        models: tuple[PtModelOrEnum, ...] | None = None,
        constants_config: PydanticToConstantsFileConfig | None = None,
        elastic_config: PydanticToElasticConfig | None = None,
        fields_config: PydanticToFieldsConfig | None = None,
        constants_line_length: int = 88,
        constants_name_transform_override_func: (
            PtConstantsNameTransformOverrideFunc | None
        ) = None,
        field_supplement_func: PtFieldSupplementFunc | None = None,
        write_constants: bool = True,
        write_schemas: bool = True,
        skip_dunder_vars: bool = True,
        skip_non_model_fields: bool = True,
        skip_private_vars: bool = True,
        skip_protected_vars: bool = True,
    ) -> PydanticToFileConfig:
        """Build a PydanticToFileConfig with optional nested namespace overrides."""
        if constants_config is None:
            constants_config = (
                PydanticToConstantsFileConfig(
                    line_length=constants_line_length,
                    name_transform_override_func=constants_name_transform_override_func,
                )
                if constants_name_transform_override_func is not None
                else PydanticToConstantsFileConfig(line_length=constants_line_length)
            )

        return PydanticToFileConfig(
            file_name=file_name,
            models=(PtExampleModel,) if models is None else models,
            constants_config=constants_config,
            elastic_config=(
                PydanticToElasticConfig() if elastic_config is None else elastic_config
            ),
            fields_config=(
                PydanticToFieldsConfig(
                    field_supplement_func=field_supplement_func,
                    skip_dunder_vars=skip_dunder_vars,
                    skip_non_model_fields=skip_non_model_fields,
                    skip_private_vars=skip_private_vars,
                    skip_protected_vars=skip_protected_vars,
                )
                if fields_config is None
                else fields_config
            ),
            write_constants=write_constants,
            write_schemas=write_schemas,
        )

    @classmethod
    def build_invalid_model_entry(
        cls, *, file_name: str = "invalid_model_entry"
    ) -> PydanticToFileConfig:
        """Build a config with a non-BaseModel/Enum models entry (skips validation)."""
        return PydanticToFileConfig.model_construct(
            file_name=file_name,
            models=(object,),
        )

    @classmethod
    def build_omitting_namespaces(
        cls,
        *,
        file_name: str = "example",
        models: tuple[PtModelOrEnum, ...] | None = None,
    ) -> PydanticToFileConfig:
        """Build a config without passing constants_config/fields_config so default_factory applies."""
        return PydanticToFileConfig(
            file_name=file_name,
            models=(PtExampleModel,) if models is None else models,
        )

    @classmethod
    def build_dataclass_example(
        cls, *, file_name: str = "dataclass_example"
    ) -> PydanticToFileConfig:
        """Build a config pointing at PtExampleDataclass as a root."""
        return cls.build(file_name=file_name, models=(PtExampleDataclass,))

    @classmethod
    def build_dataclass_owner_example(
        cls, *, file_name: str = "dataclass_owner_example"
    ) -> PydanticToFileConfig:
        """Build a config pointing at PtTraversalDataclassOwnerExampleModel."""
        return cls.build(
            file_name=file_name, models=(PtTraversalDataclassOwnerExampleModel,)
        )

    @classmethod
    def build_self_referencing_dataclass_example(
        cls, *, file_name: str = "self_referencing_dataclass_example"
    ) -> PydanticToFileConfig:
        """Build a config pointing at PtSelfReferencingExampleDataclass."""
        return cls.build(
            file_name=file_name, models=(PtSelfReferencingExampleDataclass,)
        )

    @classmethod
    def build_self_referencing_example(
        cls, *, file_name: str = "self_referencing_example"
    ) -> PydanticToFileConfig:
        """Build a config pointing at PtSelfReferencingExampleModel."""
        return cls.build(file_name=file_name, models=(PtSelfReferencingExampleModel,))

    @classmethod
    def build_supported_dataclass_types_example(
        cls, *, file_name: str = "supported_dataclass_types"
    ) -> PydanticToFileConfig:
        """Build a config pointing at PtSupportedTypesDataclass as a root."""
        return cls.build(file_name=file_name, models=(PtSupportedTypesDataclass,))

    @classmethod
    def build_supported_types_example(
        cls, *, file_name: str = "supported_types"
    ) -> PydanticToFileConfig:
        """Build a config pointing at PtSupportedTypesModel (+ arbitrary companion)."""
        return cls.build(
            file_name=file_name,
            models=(PtSupportedTypesModel, PtSupportedTypesModelArbitrary),
        )

    @classmethod
    def build_traversal_example(
        cls, *, file_name: str = "traversal_example"
    ) -> PydanticToFileConfig:
        """Build a config pointing at PtTraversalExampleModel."""
        return cls.build(file_name=file_name, models=(PtTraversalExampleModel,))


class TestPydanticToElasticConfigFactory:
    """Factory for Elasticsearch scalar mapping defaults."""

    @classmethod
    def build(
        cls,
        *,
        default_decimal_mapping: Mapping[str, Any] | None = None,
        default_float_mapping: Mapping[str, Any] | None = None,
        default_string_mapping: Mapping[str, Any] | None = None,
    ) -> PydanticToElasticConfig:
        """Build a PydanticToElasticConfig with optional mapping overrides."""
        kwargs: dict[str, Mapping[str, Any]] = {}
        if default_decimal_mapping is not None:
            kwargs["default_decimal_mapping"] = default_decimal_mapping
        if default_float_mapping is not None:
            kwargs["default_float_mapping"] = default_float_mapping
        if default_string_mapping is not None:
            kwargs["default_string_mapping"] = default_string_mapping

        return PydanticToElasticConfig(**kwargs)

    @classmethod
    def build_scaled_float(cls) -> PydanticToElasticConfig:
        """Build scaled-float overrides."""
        return cls.build(
            default_decimal_mapping={"scaling_factor": 1000.0, "type": "scaled_float"},
            default_float_mapping={"scaling_factor": 100.0, "type": "scaled_float"},
            default_string_mapping={"type": "keyword"},
        )


class TestPydanticToRunnerFactory:
    """Factory for PydanticToRunner instances used in tests."""

    @classmethod
    def yield_fixture_unpatched(cls) -> AbstractContextManager[PydanticToRunner]:
        """Yield a PydanticToRunner instance."""
        return _yield_fixture_unpatched(PydanticToRunner)


class TestConstantsFileGeneratorElasticFactory:
    """Factory for ConstantsFileGeneratorElastic instances used in tests."""

    @classmethod
    def yield_fixture_unpatched(
        cls,
    ) -> AbstractContextManager[ConstantsFileGeneratorElastic]:
        """Yield a ConstantsFileGeneratorElastic instance."""
        return _yield_fixture_unpatched(ConstantsFileGeneratorElastic)


class TestConstantsFileGeneratorTypescriptFactory:
    """Factory for ConstantsFileGeneratorTypescript instances used in tests."""

    @classmethod
    def yield_fixture_unpatched(
        cls,
    ) -> AbstractContextManager[ConstantsFileGeneratorTypescript]:
        """Yield a ConstantsFileGeneratorTypescript instance."""
        return _yield_fixture_unpatched(ConstantsFileGeneratorTypescript)


class TestOutputWriterElasticFactory:
    """Factory for OutputWriterElastic instances used in tests."""

    @classmethod
    def yield_fixture_unpatched(cls) -> AbstractContextManager[OutputWriterElastic]:
        """Yield an OutputWriterElastic instance."""
        return _yield_fixture_unpatched(OutputWriterElastic)


class TestOutputWriterTypescriptFactory:
    """Factory for OutputWriterTypescript instances used in tests."""

    @classmethod
    def yield_fixture_unpatched(
        cls,
    ) -> AbstractContextManager[OutputWriterTypescript]:
        """Yield an OutputWriterTypescript instance."""
        return _yield_fixture_unpatched(OutputWriterTypescript)


class TestPtJinjaFactory:
    """Factory for PtJinja instances used in tests."""

    @classmethod
    def yield_fixture_unpatched(cls) -> AbstractContextManager[PtJinja]:
        """Yield a PtJinja instance."""
        return _yield_fixture_unpatched(PtJinja)


class TestSchemasFileGeneratorElasticFactory:
    """Factory for SchemasFileGeneratorElastic instances used in tests."""

    @classmethod
    def yield_fixture_unpatched(
        cls,
    ) -> AbstractContextManager[SchemasFileGeneratorElastic]:
        """Yield a SchemasFileGeneratorElastic instance."""
        return _yield_fixture_unpatched(SchemasFileGeneratorElastic)


class TestSchemasFileGeneratorTypescriptFactory:
    """Factory for SchemasFileGeneratorTypescript instances used in tests."""

    @classmethod
    def yield_fixture_unpatched(
        cls,
    ) -> AbstractContextManager[SchemasFileGeneratorTypescript]:
        """Yield a SchemasFileGeneratorTypescript instance."""
        return _yield_fixture_unpatched(SchemasFileGeneratorTypescript)


class TestTypeConverterElasticFactory:
    """Factory for TypeConverterElastic instances used in tests."""

    @classmethod
    def yield_fixture_unpatched(cls) -> AbstractContextManager[TypeConverterElastic]:
        """Yield a TypeConverterElastic instance."""
        return _yield_fixture_unpatched(TypeConverterElastic)


class TestTypeConverterTypescriptFactory:
    """Factory for TypeConverterTypescript instances used in tests."""

    @classmethod
    def yield_fixture_unpatched(
        cls,
    ) -> AbstractContextManager[TypeConverterTypescript]:
        """Yield a TypeConverterTypescript instance."""
        return _yield_fixture_unpatched(TypeConverterTypescript)
