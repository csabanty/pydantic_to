"""Tests for SchemasFileGeneratorTypescript."""

from __future__ import annotations

import pytest

from pydantic_to_fixtures.pt_supported_type_cases import (
    PT_SUPPORTED_DATACLASS_TYPE_CASES,
    PT_SUPPORTED_TYPE_CASES,
    PtSupportedTypeCase,
)
from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    TestPydanticModelTraverserFactory,
    TestPydanticToFileConfigFactory,
    TestSchemasFileGeneratorTypescriptFactory,
)
from typing_utils_fixtures.supported_type_cases import (
    SUPPORTED_DATACLASS_TYPE_CASES,
    SUPPORTED_TYPE_CASES,
)

_SUPPORTED_CASE_BY_FIELD_NAME = {case.field_name: case for case in SUPPORTED_TYPE_CASES}
_SUPPORTED_DATACLASS_CASE_BY_FIELD_NAME = {
    case.field_name: case for case in SUPPORTED_DATACLASS_TYPE_CASES
}


def test_generate_schemas_content() -> None:
    """generate_schemas_content should render nested schemas from traversed fields."""
    config = TestPydanticToFileConfigFactory.build_traversal_example(
        file_name="traversal_example"
    )

    with TestPydanticModelTraverserFactory.yield_fixture_unpatched() as traverser:
        traversed_fields = tuple(traverser.iter_traversed_fields(config))

    with TestSchemasFileGeneratorTypescriptFactory.yield_fixture_unpatched() as (
        schemas_file_generator
    ):
        content = schemas_file_generator.generate_schemas_content(
            config,
            traversed_fields,
        )

    assert "export interface PtNestedExampleModel {" in content
    assert "export interface PtTraversalExampleModel {" in content
    assert "flag: boolean;" in content
    assert "count?: number;" in content
    assert "nested: PtNestedExampleModel;" in content
    assert "tags: string[];" in content


@pytest.mark.parametrize(
    "case",
    PT_SUPPORTED_TYPE_CASES,
    ids=[case.field_name for case in PT_SUPPORTED_TYPE_CASES],
)
def test_generate_schemas_content_supported_registry(
    case: PtSupportedTypeCase,
) -> None:
    """generate_schemas_content should include each registry field with its TS type."""
    config = TestPydanticToFileConfigFactory.build_supported_types_example()

    with TestPydanticModelTraverserFactory.yield_fixture_unpatched() as traverser:
        traversed_fields = tuple(traverser.iter_traversed_fields(config))

    with TestSchemasFileGeneratorTypescriptFactory.yield_fixture_unpatched() as (
        schemas_file_generator
    ):
        content = schemas_file_generator.generate_schemas_content(
            config, traversed_fields
        )

    optional_marker = (
        "?" if _SUPPORTED_CASE_BY_FIELD_NAME[case.field_name].is_optional else ""
    )

    assert "export interface PtSupportedTypesModel {" in content
    assert f"  {case.field_name}{optional_marker}: {case.typescript_type};" in content


@pytest.mark.parametrize(
    "case",
    PT_SUPPORTED_DATACLASS_TYPE_CASES,
    ids=[case.field_name for case in PT_SUPPORTED_DATACLASS_TYPE_CASES],
)
def test_generate_schemas_content_supported_dataclass_registry(
    case: PtSupportedTypeCase,
) -> None:
    """generate_schemas_content should include each dataclass-registry field with its TS type."""
    config = TestPydanticToFileConfigFactory.build_supported_dataclass_types_example()

    with TestPydanticModelTraverserFactory.yield_fixture_unpatched() as traverser:
        traversed_fields = tuple(traverser.iter_traversed_fields(config))

    with TestSchemasFileGeneratorTypescriptFactory.yield_fixture_unpatched() as (
        schemas_file_generator
    ):
        content = schemas_file_generator.generate_schemas_content(
            config, traversed_fields
        )

    optional_marker = (
        "?"
        if _SUPPORTED_DATACLASS_CASE_BY_FIELD_NAME[case.field_name].is_optional
        else ""
    )

    assert "export interface PtSupportedTypesDataclass {" in content
    assert f"  {case.field_name}{optional_marker}: {case.typescript_type};" in content
