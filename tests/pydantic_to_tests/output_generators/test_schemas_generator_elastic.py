"""Tests for SchemasFileGeneratorElastic."""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any

import pytest

from pydantic_to_fixtures.pt_supported_type_cases import (
    PT_SUPPORTED_DATACLASS_TYPE_CASES,
    PT_SUPPORTED_TYPE_CASES,
    PtSupportedTypeCase,
)
from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    PtCustomElasticMapExampleModel,
    PtUnmarkedDictExampleModel,
    TestPydanticModelTraverserFactory,
    TestPydanticToFileConfigFactory,
    TestSchemasFileGeneratorElasticFactory,
)


def _elastic_field_schema_literal(case: PtSupportedTypeCase) -> str:
    """Match one field's JSON-as-Python fragment inside the full schemas body.

    Intentionally duplicates SchemasFileGeneratorElastic._json_dumps_as_python_literal
    so the assertion stays a substring check against generated content, without a bulky
    per-case hardcoded literal in the supported-type registry.
    """
    # Prefer stdlib json over orjson here: orjson only supports 2-space indent
    # (OPT_INDENT_2), and generated elastic schemas use indent=4.
    single_field_dump = (
        json.dumps(
            {case.field_name: dict(case.elastic_mapping)},
            indent=4,
            sort_keys=True,
        )
        .replace(": true", ": True")
        .replace(": false", ": False")
        .replace(": null", ": None")
    )
    return "\n".join(single_field_dump.splitlines()[1:-1]).strip()


def test_generate_schemas_content() -> None:
    """generate_schemas_content should nest object fields from traversed fields."""
    config = TestPydanticToFileConfigFactory.build_traversal_example(
        file_name="traversal_example"
    )

    with TestPydanticModelTraverserFactory.yield_fixture_unpatched() as traverser:
        traversed_fields = tuple(traverser.iter_traversed_fields(config))

    with TestSchemasFileGeneratorElasticFactory.yield_fixture_unpatched() as (
        schemas_file_generator
    ):
        content = schemas_file_generator.generate_schemas_content(
            config,
            traversed_fields,
        )

    assert (
        "from pydantic_to.type_annotations import PydanticToElasticMapping" in content
    )
    assert "TRAVERSAL_EXAMPLE_SCHEMAS: PydanticToElasticMapping = (" in content
    assert '"count"' in content
    assert '"nested"' in content
    assert '"flag"' in content
    assert '"tags"' in content
    assert "TRAVERSAL_EXAMPLE_DYNAMIC_TEMPLATES: tuple[dict[str, Any], ...] = ()" in (
        content
    )


def test_generate_schemas_content_custom_annotation() -> None:
    """generate_schemas_content should use consumer-defined annotation behavior."""
    config = TestPydanticToFileConfigFactory.build(
        file_name="custom_elastic",
        models=(PtCustomElasticMapExampleModel,),
    )

    with TestPydanticModelTraverserFactory.yield_fixture_unpatched() as traverser:
        traversed_fields = tuple(traverser.iter_traversed_fields(config))

    with TestSchemasFileGeneratorElasticFactory.yield_fixture_unpatched() as (
        schemas_file_generator
    ):
        content = schemas_file_generator.generate_schemas_content(
            config,
            traversed_fields,
        )

    assert '"custom_values": {' in content
    assert '"dynamic": "strict"' in content
    assert '"custom_values_keyword": {' in content
    assert '"path_match": "custom_values.*"' in content


def test_generate_schemas_content_field_supplement() -> None:
    """generate_schemas_content should merge per-field schema supplements."""

    def _supplement(field_name: str, _type_hint: object) -> Mapping[str, Any]:
        return {f"{field_name}_extra": {"type": "float"}}

    config = TestPydanticToFileConfigFactory.build(field_supplement_func=_supplement)

    with TestPydanticModelTraverserFactory.yield_fixture_unpatched() as traverser:
        traversed_fields = tuple(traverser.iter_traversed_fields(config))

    with TestSchemasFileGeneratorElasticFactory.yield_fixture_unpatched() as (
        schemas_file_generator
    ):
        content = schemas_file_generator.generate_schemas_content(
            config,
            traversed_fields,
        )

    assert '"value"' in content
    assert '"value_extra"' in content
    assert '"type": "float"' in content


def test_generate_schemas_content_unmarked_dict() -> None:
    """generate_schemas_content should include field_name and type_hint in dict errors."""
    config = TestPydanticToFileConfigFactory.build(models=(PtUnmarkedDictExampleModel,))

    with TestPydanticModelTraverserFactory.yield_fixture_unpatched() as traverser:
        traversed_fields = tuple(traverser.iter_traversed_fields(config))

    with (
        TestSchemasFileGeneratorElasticFactory.yield_fixture_unpatched() as (
            schemas_file_generator
        ),
        pytest.raises(
            ValueError,
            match=(
                r"field_name='scores' type_hint=dict\[str, float\].*"
                r"PydanticToElasticFlattenedDictField"
            ),
        ),
    ):
        schemas_file_generator.generate_schemas_content(config, traversed_fields)


@pytest.mark.parametrize(
    "case",
    PT_SUPPORTED_TYPE_CASES,
    ids=[case.field_name for case in PT_SUPPORTED_TYPE_CASES],
)
def test_generate_schemas_content_supported_registry(
    case: PtSupportedTypeCase,
) -> None:
    """generate_schemas_content should include each registry field mapping."""
    config = TestPydanticToFileConfigFactory.build_supported_types_example()

    with TestPydanticModelTraverserFactory.yield_fixture_unpatched() as traverser:
        traversed_fields = tuple(traverser.iter_traversed_fields(config))

    with TestSchemasFileGeneratorElasticFactory.yield_fixture_unpatched() as (
        schemas_file_generator
    ):
        content = schemas_file_generator.generate_schemas_content(
            config, traversed_fields
        )

    assert "SUPPORTED_TYPES_SCHEMAS: PydanticToElasticMapping = (" in content
    assert _elastic_field_schema_literal(case) in content


@pytest.mark.parametrize(
    "case",
    PT_SUPPORTED_DATACLASS_TYPE_CASES,
    ids=[case.field_name for case in PT_SUPPORTED_DATACLASS_TYPE_CASES],
)
def test_generate_schemas_content_supported_dataclass_registry(
    case: PtSupportedTypeCase,
) -> None:
    """generate_schemas_content should include each dataclass-registry field mapping."""
    config = TestPydanticToFileConfigFactory.build_supported_dataclass_types_example()

    with TestPydanticModelTraverserFactory.yield_fixture_unpatched() as traverser:
        traversed_fields = tuple(traverser.iter_traversed_fields(config))

    with TestSchemasFileGeneratorElasticFactory.yield_fixture_unpatched() as (
        schemas_file_generator
    ):
        content = schemas_file_generator.generate_schemas_content(
            config, traversed_fields
        )

    assert "SUPPORTED_DATACLASS_TYPES_SCHEMAS: PydanticToElasticMapping = (" in content
    assert _elastic_field_schema_literal(case) in content
