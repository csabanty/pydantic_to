"""Factories for pydantic_to test fixtures."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from contextlib import AbstractContextManager, nullcontext
from enum import Enum
from types import MappingProxyType
from typing import Any, Final, TypeVar
from unittest.mock import patch
from uuid import uuid4

from polyfactory import Use
from polyfactory.factories.pydantic_factory import ModelFactory
from pydantic import BaseModel

from pydantic_to.dtos.internal_dtos import PtTraversedField, PtType
from pydantic_to.output_generators import (
    ConstantsFileGeneratorElastic,
    ConstantsFileGeneratorPyArrow,
    ConstantsFileGeneratorTypescript,
    SchemasFileGeneratorElastic,
    SchemasFileGeneratorPyArrow,
    SchemasFileGeneratorTypescript,
)
from pydantic_to.output_generators.pt_jinja import PtJinja
from pydantic_to.output_writers import (
    OutputWriterElastic,
    OutputWriterPyArrow,
    OutputWriterTypescript,
)
from pydantic_to.pt_config import (
    PtConstantsConfig,
    PtConstantsNameTransformInput,
    PtConstantsOutputFileNameInput,
    PtElasticConfig,
    PtFieldsConfig,
    PtFieldSupplementInput,
    PtFileConfig,
    PtOutputType,
    PtPyArrowConfig,
    PtSchemasConfig,
    PtSchemasOutputFileNameInput,
    PtStyleConfig,
    PtTypescriptConfig,
)
from pydantic_to.pt_custom_annotations.base_type_annotation import (
    BaseCustomTypeAnnotation,
)
from pydantic_to.pt_runner import PtRunner
from pydantic_to.type_converters.type_converter_elastic import TypeConverterElastic
from pydantic_to.type_converters.type_converter_pyarrow import TypeConverterPyArrow
from pydantic_to.type_converters.type_converter_typescript import (
    TypeConverterTypescript,
)
from pydantic_to.utils.model_traverser import PtModelTraverser
from pydantic_to_fixtures.fixture_pt_types import (
    PtExampleDataclass,
    PtExampleModel,
    PtSelfReferencingExampleDataclass,
    PtSelfReferencingExampleModel,
    PtTraversalDataclassOwnerExampleModel,
    PtTraversalExampleModel,
)
from pydantic_to_fixtures.pt_supported_type_cases import (
    PtSupportedTypesDataclass,
    PtSupportedTypesModel,
    PtSupportedTypesModelArbitrary,
    PtSupportedTypesTypedDict,
)

# Keep typing.TypeVar (not PEP 695 type params) for Python 3.10+ library support.
_TFixture = TypeVar("_TFixture")


def _build_random_file_name() -> str:
    """Build a random output file stem for PtFileConfig fuzzing."""
    return f"example_{uuid4().hex[:8]}"


def _custom_field_supplement_func(context: PtFieldSupplementInput) -> Mapping[str, Any]:
    """Return a deterministic sibling field mapping for custom override tests."""
    return {
        f"{context.field_name}{TestPtFieldsConfigFactory.CUSTOM_OVERRIDE_SUPPLEMENT_SUFFIX}": (
            dict(TestPtFieldsConfigFactory.CUSTOM_OVERRIDE_SUPPLEMENT_MAPPING)
        )
    }


def _custom_name_transform_override_func(context: PtConstantsNameTransformInput) -> str:
    """Apply a predictable constant-name override for custom override tests."""
    if context.raw_value.startswith("user_"):
        return context.transformed_value.replace("USER_", "").replace("_DATA__", "__")

    return context.transformed_value


def _identity_name_transform_override_func(
    context: PtConstantsNameTransformInput,
) -> str:
    """Return transformed_value unchanged for polyfactory fuzzing defaults."""
    return context.transformed_value


def _yield_fixture_unpatched(
    factory: Callable[[], _TFixture],
) -> AbstractContextManager[_TFixture]:
    """Context manager with no teardown for simple stateless factories."""
    return nullcontext(factory())


class _ConcreteBaseCustomTypeAnnotation(BaseCustomTypeAnnotation):
    """Minimal concrete annotation for testing abstract property defaults."""

    output_type = PtOutputType.TYPESCRIPT
    python_type = None


class TestBaseCustomTypeAnnotationFactory:
    """Factory for concrete BaseCustomTypeAnnotation instances used in tests."""

    @classmethod
    def yield_fixture_unpatched(
        cls,
    ) -> AbstractContextManager[BaseCustomTypeAnnotation]:
        """Yield an unpatched concrete BaseCustomTypeAnnotation instance."""
        return _yield_fixture_unpatched(_ConcreteBaseCustomTypeAnnotation)


class TestConstantsFileGeneratorElasticFactory:
    """Factory for ConstantsFileGeneratorElastic instances used in tests."""

    @classmethod
    def yield_fixture_unpatched(
        cls,
    ) -> AbstractContextManager[ConstantsFileGeneratorElastic]:
        """Yield an unpatched ConstantsFileGeneratorElastic instance.

        Dependencies are intentionally left unpatched to provide more thorough
        coverage, even if this is repetitive and not strictly a unit test.
        """
        return _yield_fixture_unpatched(ConstantsFileGeneratorElastic)


class TestConstantsFileGeneratorPyArrowFactory:
    """Factory for ConstantsFileGeneratorPyArrow instances used in tests."""

    @classmethod
    def yield_fixture_unpatched(
        cls,
    ) -> AbstractContextManager[ConstantsFileGeneratorPyArrow]:
        """Yield an unpatched ConstantsFileGeneratorPyArrow instance.

        Dependencies are intentionally left unpatched to provide more thorough
        coverage, even if this is repetitive and not strictly a unit test.
        """
        return _yield_fixture_unpatched(ConstantsFileGeneratorPyArrow)


class TestConstantsFileGeneratorTypescriptFactory:
    """Factory for ConstantsFileGeneratorTypescript instances used in tests."""

    @classmethod
    def yield_fixture_unpatched(
        cls,
    ) -> AbstractContextManager[ConstantsFileGeneratorTypescript]:
        """Yield an unpatched ConstantsFileGeneratorTypescript instance.

        Dependencies are intentionally left unpatched to provide more thorough
        coverage, even if this is repetitive and not strictly a unit test.
        """
        return _yield_fixture_unpatched(ConstantsFileGeneratorTypescript)


class TestOutputWriterElasticFactory:
    """Factory for OutputWriterElastic instances used in tests."""

    @classmethod
    def yield_fixture_unpatched(cls) -> AbstractContextManager[OutputWriterElastic]:
        """Yield an unpatched OutputWriterElastic instance.

        Dependencies are intentionally left unpatched to provide more thorough
        coverage, even if this is repetitive and not strictly a unit test.
        """
        return _yield_fixture_unpatched(OutputWriterElastic)


class TestOutputWriterPyArrowFactory:
    """Factory for OutputWriterPyArrow instances used in tests."""

    @classmethod
    def yield_fixture_unpatched(cls) -> AbstractContextManager[OutputWriterPyArrow]:
        """Yield an unpatched OutputWriterPyArrow instance.

        Dependencies are intentionally left unpatched to provide more thorough
        coverage, even if this is repetitive and not strictly a unit test.
        """
        return _yield_fixture_unpatched(OutputWriterPyArrow)


class TestOutputWriterTypescriptFactory:
    """Factory for OutputWriterTypescript instances used in tests."""

    @classmethod
    def yield_fixture_unpatched(
        cls,
    ) -> AbstractContextManager[OutputWriterTypescript]:
        """Yield an unpatched OutputWriterTypescript instance.

        Dependencies are intentionally left unpatched to provide more thorough
        coverage, even if this is repetitive and not strictly a unit test.
        """
        return _yield_fixture_unpatched(OutputWriterTypescript)


class TestPtConstantsConfigFactory(ModelFactory[PtConstantsConfig]):
    """Polyfactory ModelFactory for PtConstantsConfig instances used in tests."""

    __model__ = PtConstantsConfig

    CUSTOM_OVERRIDE_LINE_LENGTH: Final[int] = 60

    name_transform_override_func = Use(lambda: _identity_name_transform_override_func)
    output_file_name_func = Use(lambda: PtConstantsConfig().output_file_name_func)

    @classmethod
    def build_minimal(cls, **kwargs: Any) -> PtConstantsConfig:
        """Build a deterministic minimal PtConstantsConfig without random defaults."""
        return PtConstantsConfig(**kwargs)

    @classmethod
    def build_with_custom_overrides(cls, **kwargs: Any) -> PtConstantsConfig:
        """Build a PtConstantsConfig overriding every configurable field."""
        defaults: dict[str, Any] = {
            "line_length": cls.CUSTOM_OVERRIDE_LINE_LENGTH,
            "name_transform_override_func": _custom_name_transform_override_func,
        }
        defaults.update(kwargs)
        return cls.build(**defaults)


class TestPtElasticConfigFactory(ModelFactory[PtElasticConfig]):
    """Polyfactory ModelFactory for Elasticsearch scalar mapping defaults."""

    __model__ = PtElasticConfig

    CUSTOM_OVERRIDE_DECIMAL_MAPPING: Final[Mapping[str, Any]] = MappingProxyType(
        {"scaling_factor": 1000.0, "type": "scaled_float"}
    )
    CUSTOM_OVERRIDE_FLOAT_MAPPING: Final[Mapping[str, Any]] = MappingProxyType(
        {"scaling_factor": 100.0, "type": "scaled_float"}
    )
    CUSTOM_OVERRIDE_STRING_MAPPING: Final[Mapping[str, Any]] = MappingProxyType(
        {"type": "keyword"}
    )

    @classmethod
    def build_minimal(cls, **kwargs: Any) -> PtElasticConfig:
        """Build a deterministic minimal PtElasticConfig without random defaults."""
        return PtElasticConfig(**kwargs)

    @classmethod
    def build_with_custom_overrides(cls, **kwargs: Any) -> PtElasticConfig:
        """Build a PtElasticConfig overriding every scalar default mapping."""
        defaults: dict[str, Any] = {
            "default_decimal_mapping": dict(cls.CUSTOM_OVERRIDE_DECIMAL_MAPPING),
            "default_float_mapping": dict(cls.CUSTOM_OVERRIDE_FLOAT_MAPPING),
            "default_string_mapping": dict(cls.CUSTOM_OVERRIDE_STRING_MAPPING),
        }
        defaults.update(kwargs)
        return cls.build_minimal(**defaults)


class TestPtFieldsConfigFactory(ModelFactory[PtFieldsConfig]):
    """Polyfactory ModelFactory for PtFieldsConfig instances used in tests."""

    __model__ = PtFieldsConfig

    CUSTOM_OVERRIDE_SUPPLEMENT_MAPPING: Final[Mapping[str, str]] = MappingProxyType(
        {"type": "keyword"}
    )
    CUSTOM_OVERRIDE_SUPPLEMENT_SUFFIX: Final[str] = "_supplement"

    field_supplement_func = None

    @classmethod
    def build_minimal(cls, **kwargs: Any) -> PtFieldsConfig:
        """Build a deterministic minimal PtFieldsConfig without random defaults."""
        return PtFieldsConfig(**kwargs)

    @classmethod
    def build_with_custom_overrides(cls, **kwargs: Any) -> PtFieldsConfig:
        """Build a PtFieldsConfig overriding every skip flag and supplement hook."""
        defaults: dict[str, Any] = {
            "field_supplement_func": _custom_field_supplement_func,
            "skip_dunder_vars": False,
            "skip_non_model_fields": False,
            "skip_private_vars": False,
            "skip_protected_vars": False,
        }
        defaults.update(kwargs)
        return cls.build(**defaults)


class TestPtFileConfigFactory(ModelFactory[PtFileConfig]):
    """Polyfactory ModelFactory for PtFileConfig instances used in tests."""

    __model__ = PtFileConfig

    constants_config = Use(lambda: TestPtConstantsConfigFactory.build_minimal())  # noqa: PLW0108 - deferred factory call
    elastic_config = Use(lambda: TestPtElasticConfigFactory.build_minimal())  # noqa: PLW0108 - deferred factory call
    fields_config = Use(lambda: TestPtFieldsConfigFactory.build_minimal())  # noqa: PLW0108 - deferred factory call
    file_name = Use(_build_random_file_name)
    models = (PtExampleModel,)
    pyarrow_config = Use(PtPyArrowConfig)
    schemas_config = Use(lambda: TestPtSchemasConfigFactory.build_minimal())  # noqa: PLW0108 - deferred factory call
    style_config = Use(lambda: TestPtStyleConfigFactory.build_minimal(sort_keys=True))
    typescript_config = Use(lambda: TestPtTypescriptConfigFactory.build_minimal())  # noqa: PLW0108 - deferred factory call

    @classmethod
    def build_dataclass_example(
        cls, *, file_name: str = "dataclass_example", **kwargs: Any
    ) -> PtFileConfig:
        """Build a config pointing at PtExampleDataclass as a root."""
        return cls.build(file_name=file_name, models=(PtExampleDataclass,), **kwargs)

    @classmethod
    def build_dataclass_owner_example(
        cls, *, file_name: str = "dataclass_owner_example", **kwargs: Any
    ) -> PtFileConfig:
        """Build a config pointing at PtTraversalDataclassOwnerExampleModel."""
        return cls.build(
            file_name=file_name,
            models=(PtTraversalDataclassOwnerExampleModel,),
            **kwargs,
        )

    @classmethod
    def build_invalid_model_entry(
        cls, *, file_name: str = "invalid_model_entry"
    ) -> PtFileConfig:
        """Build a config with a non-BaseModel/Enum models entry (skips validation)."""
        return PtFileConfig.model_construct(
            file_name=file_name,
            models=(object,),
        )

    @classmethod
    def build_minimal(cls, **kwargs: Any) -> PtFileConfig:
        """Build a deterministic minimal PtFileConfig without random defaults."""
        defaults: dict[str, Any] = {
            "file_name": "example",
            "models": (PtExampleModel,),
        }
        defaults.update(kwargs)
        return PtFileConfig(**defaults)

    @classmethod
    def build_omitting_namespaces(
        cls,
        *,
        file_name: str = "example",
        models: tuple[type[BaseModel | Enum | object], ...] | None = None,
    ) -> PtFileConfig:
        """Build a config without passing constants_config/fields_config so default_factory applies."""
        return PtFileConfig(
            file_name=file_name,
            models=(PtExampleModel,) if models is None else models,
        )

    @classmethod
    def build_self_referencing_dataclass_example(
        cls, *, file_name: str = "self_referencing_dataclass_example", **kwargs: Any
    ) -> PtFileConfig:
        """Build a config pointing at PtSelfReferencingExampleDataclass."""
        return cls.build(
            file_name=file_name,
            models=(PtSelfReferencingExampleDataclass,),
            **kwargs,
        )

    @classmethod
    def build_self_referencing_example(
        cls, *, file_name: str = "self_referencing_example", **kwargs: Any
    ) -> PtFileConfig:
        """Build a config pointing at PtSelfReferencingExampleModel."""
        return cls.build(
            file_name=file_name,
            models=(PtSelfReferencingExampleModel,),
            **kwargs,
        )

    @classmethod
    def build_supported_dataclass_types_example(
        cls, *, file_name: str = "supported_dataclass_types", **kwargs: Any
    ) -> PtFileConfig:
        """Build a config pointing at PtSupportedTypesDataclass as a root."""
        return cls.build(
            file_name=file_name,
            models=(PtSupportedTypesDataclass,),
            **kwargs,
        )

    @classmethod
    def build_supported_typed_dict_types_example(
        cls, *, file_name: str = "supported_typed_dict_types", **kwargs: Any
    ) -> PtFileConfig:
        """Build a config pointing at PtSupportedTypesTypedDict as a root."""
        return cls.build(
            file_name=file_name,
            models=(PtSupportedTypesTypedDict,),
            **kwargs,
        )

    @classmethod
    def build_supported_types_example(
        cls, *, file_name: str = "supported_types", **kwargs: Any
    ) -> PtFileConfig:
        """Build a config pointing at PtSupportedTypesModel (+ arbitrary companion)."""
        return cls.build(
            file_name=file_name,
            models=(PtSupportedTypesModel, PtSupportedTypesModelArbitrary),
            **kwargs,
        )

    @classmethod
    def build_traversal_example(
        cls, *, file_name: str = "traversal_example", **kwargs: Any
    ) -> PtFileConfig:
        """Build a config pointing at PtTraversalExampleModel."""
        return cls.build(
            file_name=file_name,
            models=(PtTraversalExampleModel,),
            **kwargs,
        )


class TestPtConstantsNameTransformInputFactory(
    ModelFactory[PtConstantsNameTransformInput]
):
    """Build immutable constant naming callback contexts."""

    __model__ = PtConstantsNameTransformInput


class TestPtFieldSupplementInputFactory(ModelFactory[PtFieldSupplementInput]):
    """Build immutable supplement callback contexts."""

    __model__ = PtFieldSupplementInput
    type_hint = Use(lambda: str)


class TestPtConstantsOutputFileNameInputFactory(
    ModelFactory[PtConstantsOutputFileNameInput]
):
    """Build immutable output filename callback contexts."""

    __model__ = PtConstantsOutputFileNameInput


class TestPtSchemasOutputFileNameInputFactory(
    ModelFactory[PtSchemasOutputFileNameInput]
):
    """Build immutable schema output filename callback contexts."""

    __model__ = PtSchemasOutputFileNameInput


class TestPtSchemasConfigFactory(ModelFactory[PtSchemasConfig]):
    """Build schema generation configurations with predictable callbacks."""

    __model__ = PtSchemasConfig
    output_file_name_func = Use(lambda: PtSchemasConfig().output_file_name_func)

    @classmethod
    def build_minimal(cls, **kwargs: Any) -> PtSchemasConfig:
        """Build a schema configuration using library defaults."""
        return PtSchemasConfig(**kwargs)


class TestPtStyleConfigFactory(ModelFactory[PtStyleConfig]):
    """Build generated output style configurations for tests."""

    __model__ = PtStyleConfig

    @classmethod
    def build_minimal(cls, **kwargs: Any) -> PtStyleConfig:
        """Build a style configuration with deterministic library defaults."""
        return PtStyleConfig(**kwargs)


class TestPtJinjaFactory:
    """Factory for PtJinja instances used in tests."""

    @classmethod
    def yield_fixture_unpatched(cls) -> AbstractContextManager[PtJinja]:
        """Yield an unpatched PtJinja instance.

        Dependencies are intentionally left unpatched to provide more thorough
        coverage, even if this is repetitive and not strictly a unit test.
        """
        return _yield_fixture_unpatched(PtJinja)


class TestPtModelTraverserFactory:
    """Factory for PtModelTraverser instances used in tests."""

    @classmethod
    def yield_fixture_unpatched(
        cls,
    ) -> AbstractContextManager[PtModelTraverser]:
        """Yield an unpatched PtModelTraverser instance.

        Dependencies are intentionally left unpatched to provide more thorough
        coverage, even if this is repetitive and not strictly a unit test.
        """
        return _yield_fixture_unpatched(PtModelTraverser)


class TestPtRunnerFactory:
    """Factory for PtRunner instances used in tests."""

    @classmethod
    def yield_fixture_unpatched(cls) -> AbstractContextManager[PtRunner]:
        """Yield an unpatched PtRunner instance.

        Dependencies are intentionally left unpatched to provide more thorough
        coverage, even if this is repetitive and not strictly a unit test.
        """
        return _yield_fixture_unpatched(PtRunner)


class TestPtTraversedFieldFactory(ModelFactory[PtTraversedField]):
    """Polyfactory ModelFactory for PtTraversedField instances used in tests."""

    __model__ = PtTraversedField

    type_hint = Use(lambda: str)

    @classmethod
    def build_minimal(cls, **kwargs: Any) -> PtTraversedField:
        """Build a deterministic minimal PtTraversedField without random defaults."""
        model_name = kwargs.get("model_name", "PtExampleModel")
        defaults: dict[str, Any] = {
            "field_name": "value",
            "field_path": "value",
            "model_name": model_name,
            "nested_model_name": None,
            "optional": False,
            "pt_type": PtType.STR,
            "root_model_name": model_name,
            "type_hint": str,
        }
        defaults.update(kwargs)
        return PtTraversedField(**defaults)


class TestPtPyArrowConfigFactory(ModelFactory[PtPyArrowConfig]):
    """Polyfactory ModelFactory for PyArrow scalar type defaults."""

    __model__ = PtPyArrowConfig

    @classmethod
    def build_minimal(cls, **kwargs: Any) -> PtPyArrowConfig:
        """Build a deterministic minimal PtPyArrowConfig without random defaults."""
        return PtPyArrowConfig(**kwargs)


class TestPtTypescriptConfigFactory(ModelFactory[PtTypescriptConfig]):
    """Polyfactory ModelFactory for TypeScript scalar type defaults."""

    __model__ = PtTypescriptConfig

    @classmethod
    def build_minimal(cls, **kwargs: Any) -> PtTypescriptConfig:
        """Build a deterministic minimal PtTypescriptConfig without random defaults."""
        return PtTypescriptConfig(**kwargs)


class TestSchemasFileGeneratorElasticFactory:
    """Factory for SchemasFileGeneratorElastic instances used in tests."""

    @classmethod
    def yield_fixture_unpatched(
        cls,
    ) -> AbstractContextManager[SchemasFileGeneratorElastic]:
        """Yield an unpatched SchemasFileGeneratorElastic instance.

        Dependencies are intentionally left unpatched to provide more thorough
        coverage, even if this is repetitive and not strictly a unit test.
        """
        return _yield_fixture_unpatched(SchemasFileGeneratorElastic)


class TestSchemasFileGeneratorPyArrowFactory:
    """Factory for SchemasFileGeneratorPyArrow instances used in tests."""

    @classmethod
    def yield_fixture_unpatched(
        cls,
    ) -> AbstractContextManager[SchemasFileGeneratorPyArrow]:
        """Yield an unpatched SchemasFileGeneratorPyArrow instance.

        Dependencies are intentionally left unpatched to provide more thorough
        coverage, even if this is repetitive and not strictly a unit test.
        """
        return _yield_fixture_unpatched(SchemasFileGeneratorPyArrow)


class TestSchemasFileGeneratorTypescriptFactory:
    """Factory for SchemasFileGeneratorTypescript instances used in tests."""

    @classmethod
    def yield_fixture_unpatched(
        cls,
    ) -> AbstractContextManager[SchemasFileGeneratorTypescript]:
        """Yield an unpatched SchemasFileGeneratorTypescript instance.

        Dependencies are intentionally left unpatched to provide more thorough
        coverage, even if this is repetitive and not strictly a unit test.
        """
        return _yield_fixture_unpatched(SchemasFileGeneratorTypescript)


class TestTypeConverterElasticFactory:
    """Factory for TypeConverterElastic instances used in tests."""

    @classmethod
    def yield_fixture_unpatched(cls) -> AbstractContextManager[TypeConverterElastic]:
        """Yield an unpatched TypeConverterElastic instance.

        Dependencies are intentionally left unpatched to provide more thorough
        coverage, even if this is repetitive and not strictly a unit test.
        """
        return _yield_fixture_unpatched(TypeConverterElastic)


class TestTypeConverterPyArrowFactory:
    """Factory for TypeConverterPyArrow instances used in tests."""

    @classmethod
    def yield_fixture_unpatched(cls) -> AbstractContextManager[TypeConverterPyArrow]:
        """Yield an unpatched TypeConverterPyArrow instance.

        Dependencies are intentionally left unpatched to provide more thorough
        coverage, even if this is repetitive and not strictly a unit test.
        """
        return _yield_fixture_unpatched(TypeConverterPyArrow)


class TestTypeConverterTypescriptFactory:
    """Factory for TypeConverterTypescript instances used in tests."""

    @classmethod
    def yield_fixture_unpatched(
        cls,
    ) -> AbstractContextManager[TypeConverterTypescript]:
        """Yield an unpatched TypeConverterTypescript instance.

        Dependencies are intentionally left unpatched to provide more thorough
        coverage, even if this is repetitive and not strictly a unit test.
        """
        return _yield_fixture_unpatched(TypeConverterTypescript)


def yield_patch_base_type_converter_no_structured_models() -> AbstractContextManager[
    Any
]:
    """Patch get_model_types in base_type_converter to return an empty tuple."""
    return patch(
        "pydantic_to.type_converters.base_type_converter.get_python_type.get_model_types",
        return_value=(),
    )


def yield_patch_base_type_converter_pt_type(
    pt_type: Any,
) -> AbstractContextManager[Any]:
    """Patch PtType.from_python_type in base_type_converter to return pt_type."""
    return patch(
        "pydantic_to.type_converters.base_type_converter.PtType.from_python_type",
        return_value=pt_type,
    )
