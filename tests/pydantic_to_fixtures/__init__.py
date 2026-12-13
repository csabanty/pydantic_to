"""Shared supported-type fixtures and registries for test packages."""

from __future__ import annotations

from pydantic_to_fixtures.fixture_advanced_types import (
    AdvancedAnnotatedAlias,
    AdvancedChainedAlias,
    AdvancedComputedModel,
    AdvancedComputedSubclass,
    AdvancedMappingAlias,
    AdvancedOptionalAlias,
    AdvancedSelfDataclass,
    AdvancedSelfModel,
    AdvancedSelfSubclass,
    AdvancedUnionAlias,
)
from pydantic_to_fixtures.fixture_dataclass import (
    SupportedTypesDataclass,
)
from pydantic_to_fixtures.fixture_pydantic_model import (
    SupportedTypesModel,
    SupportedTypesModelArbitrary,
)
from pydantic_to_fixtures.fixture_typed_dict import (
    SupportedTypesTypedDict,
)
from pydantic_to_fixtures.fixture_types import (
    SupportedAliasedEnum,
    SupportedBoolEnum,
    SupportedCatVariant,
    SupportedCustomClass,
    SupportedDogVariant,
    SupportedEmptyEnum,
    SupportedExampleDateEnum,
    SupportedExampleEnum,
    SupportedExampleIntEnum,
    SupportedExampleStrEnum,
    SupportedExampleTypedDict,
    SupportedExampleTypedDictOptional,
    SupportedInheritedTypedDict,
    SupportedMixedEnum,
    SupportedNestedModel,
    SupportedNewType,
    SupportedPydanticDataclass,
    SupportedScoreMap,
    SupportedStdDataclass,
    SupportedStructuredDataclass,
)
from pydantic_to_fixtures.supported_type_case import SupportedTypeCase
from pydantic_to_fixtures.supported_type_cases import (
    SUPPORTED_ARBITRARY_TYPE_CASES,
    SUPPORTED_DATACLASS_TYPE_CASES,
    SUPPORTED_STANDARD_TYPE_CASES,
    SUPPORTED_TYPE_CASES,
    require_unique_supported_type_field_names,
    supported_types_model_for_case,
)

__all__ = (
    "SUPPORTED_ARBITRARY_TYPE_CASES",
    "SUPPORTED_DATACLASS_TYPE_CASES",
    "SUPPORTED_STANDARD_TYPE_CASES",
    "SUPPORTED_TYPE_CASES",
    "AdvancedAnnotatedAlias",
    "AdvancedChainedAlias",
    "AdvancedComputedModel",
    "AdvancedComputedSubclass",
    "AdvancedMappingAlias",
    "AdvancedOptionalAlias",
    "AdvancedSelfDataclass",
    "AdvancedSelfModel",
    "AdvancedSelfSubclass",
    "AdvancedUnionAlias",
    "SupportedAliasedEnum",
    "SupportedBoolEnum",
    "SupportedCatVariant",
    "SupportedCustomClass",
    "SupportedDogVariant",
    "SupportedEmptyEnum",
    "SupportedExampleDateEnum",
    "SupportedExampleEnum",
    "SupportedExampleIntEnum",
    "SupportedExampleStrEnum",
    "SupportedExampleTypedDict",
    "SupportedExampleTypedDictOptional",
    "SupportedInheritedTypedDict",
    "SupportedMixedEnum",
    "SupportedNestedModel",
    "SupportedNewType",
    "SupportedPydanticDataclass",
    "SupportedScoreMap",
    "SupportedStdDataclass",
    "SupportedStructuredDataclass",
    "SupportedTypeCase",
    "SupportedTypesDataclass",
    "SupportedTypesModel",
    "SupportedTypesModelArbitrary",
    "SupportedTypesTypedDict",
    "require_unique_supported_type_field_names",
    "supported_types_model_for_case",
)
