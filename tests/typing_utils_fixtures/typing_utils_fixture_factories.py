"""Factories for typing_utils test fixtures."""

from __future__ import annotations

from typing_utils_fixtures.supported_type_cases import (
    SUPPORTED_ARBITRARY_TYPE_CASES,
    SUPPORTED_DATACLASS_TYPE_CASES,
    SUPPORTED_STANDARD_TYPE_CASES,
    SUPPORTED_TYPE_CASES,
    SupportedTypeCase,
    SupportedTypesDataclass,
    SupportedTypesModel,
    SupportedTypesModelArbitrary,
    require_unique_supported_type_field_names,
    supported_types_model_for_case,
)

# Explicit public surface for this fixtures package: AGENTS normally reserves __all__ for
# root package __init__.py files, but this non-init module is the import hub for the shared
# supported-type registry, so __all__ documents/re-exports that intentional surface.
__all__ = (
    "SUPPORTED_ARBITRARY_TYPE_CASES",
    "SUPPORTED_DATACLASS_TYPE_CASES",
    "SUPPORTED_STANDARD_TYPE_CASES",
    "SUPPORTED_TYPE_CASES",
    "SupportedTypeCase",
    "SupportedTypesDataclass",
    "SupportedTypesModel",
    "SupportedTypesModelArbitrary",
    "require_unique_supported_type_field_names",
    "supported_types_model_for_case",
)
