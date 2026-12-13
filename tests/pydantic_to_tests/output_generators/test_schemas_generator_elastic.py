"""Tests for SchemasFileGeneratorElastic."""

from __future__ import annotations

import ast
import json
import logging
from collections.abc import Mapping
from types import MappingProxyType
from typing import Any

import pytest

from pydantic_to.pt_config import PtFieldSupplementInput
from pydantic_to_fixtures.fixture_pt_types import (
    PtCustomElasticMapExampleModel,
    PtCustomElasticMapListExampleModel,
    PtExampleModel,
    PtExampleStatusEnum,
    PtInvalidNestedAnnotationTypedDict,
    PtInvalidOverriddenAnnotationTypedDict,
    PtNullableAnnotationTypedDict,
    PtStructuredUnionConflictOwner,
    PtStructuredUnionOwner,
    PtTerminalMappingOwner,
    PtUnmarkedDictExampleModel,
)
from pydantic_to_fixtures.pt_supported_type_cases import (
    PT_SUPPORTED_DATACLASS_TYPE_CASES,
    PT_SUPPORTED_TYPE_CASES,
    PtSupportedTypeCase,
)
from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    TestPtElasticConfigFactory,
    TestPtFieldsConfigFactory,
    TestPtFileConfigFactory,
    TestPtModelTraverserFactory,
    TestPtStyleConfigFactory,
    TestSchemasFileGeneratorElasticFactory,
)


@pytest.mark.parametrize(
    "model_class",
    (PtInvalidNestedAnnotationTypedDict, PtInvalidOverriddenAnnotationTypedDict),
)
def test_generate_schemas_content_rejects_invalid_annotation(model_class: type) -> None:
    """Generation validates nested markers even when an outer marker replaces the mapping."""
    config = TestPtFileConfigFactory.build(models=(model_class,))
    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        fields = tuple(traverser.iter_traversed_fields(config))

    with (
        TestSchemasFileGeneratorElasticFactory.yield_fixture_unpatched() as generator,
        pytest.raises(TypeError, match="PtElasticTextField requires a str field"),
    ):
        generator.generate_schemas_content(config, fields)


def test_generate_schemas_content_nullable_annotations() -> None:
    """Nullable fields keep valid overrides and expand the nested model normally."""
    config = TestPtFileConfigFactory.build(models=(PtNullableAnnotationTypedDict,))
    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        fields = tuple(traverser.iter_traversed_fields(config))

    with TestSchemasFileGeneratorElasticFactory.yield_fixture_unpatched() as generator:
        content = generator.generate_schemas_content(config, fields)

    assignments = {
        node.target.id: ast.literal_eval(node.value)
        for node in ast.parse(content).body
        if isinstance(node, ast.AnnAssign)
        and isinstance(node.target, ast.Name)
        and node.value is not None
    }
    assert assignments == {
        "PT_NULLABLE_ANNOTATION_TYPED_DICT_ELASTIC_DYNAMIC_TEMPLATES": (),
        "PT_NULLABLE_ANNOTATION_TYPED_DICT_ELASTIC_SCHEMAS": {
            "mapping": {"type": "flattened"},
            "model": {
                "properties": {"flag": {"type": "boolean"}},
                "type": "object",
            },
            "text": {"type": "text"},
        },
    }


def test_generate_schemas_content_structured_union() -> None:
    """Merge union variants even when they share an object field at the same path."""
    config = TestPtFileConfigFactory.build(models=(PtStructuredUnionOwner,))
    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        fields = tuple(traverser.iter_traversed_fields(config))

    with TestSchemasFileGeneratorElasticFactory.yield_fixture_unpatched() as generator:
        content = generator.generate_schemas_content(config, fields)

    assignments = {
        node.target.id: ast.literal_eval(node.value)
        for node in ast.parse(content).body
        if isinstance(node, ast.AnnAssign)
        and isinstance(node.target, ast.Name)
        and node.value is not None
    }
    properties = {
        "kind": {
            "fields": {"keyword": {"ignore_above": 256, "type": "keyword"}},
            "type": "text",
        },
        "shared": {
            "properties": {"first": {"type": "long"}, "second": {"type": "boolean"}},
            "type": "object",
        },
    }
    assert assignments == {
        "PT_STRUCTURED_UNION_OWNER_ELASTIC_SCHEMAS": {
            "choice": {"properties": properties, "type": "object"},
            "choices": {"properties": properties, "type": "nested"},
            "typed": {
                "properties": {
                    "children": {"properties": {}, "type": "nested"},
                    "name": {
                        "fields": {"keyword": {"ignore_above": 256, "type": "keyword"}},
                        "type": "text",
                    },
                    "note": {
                        "fields": {"keyword": {"ignore_above": 256, "type": "keyword"}},
                        "type": "text",
                    },
                    "nullable": {"type": "long"},
                    "optional": {"type": "long"},
                },
                "type": "object",
            },
        },
        "PT_STRUCTURED_UNION_OWNER_ELASTIC_DYNAMIC_TEMPLATES": (),
    }


def test_generate_schemas_content_structured_union_conflict() -> None:
    """Reject conflicting mappings across shared union fields."""
    config = TestPtFileConfigFactory.build(models=(PtStructuredUnionConflictOwner,))
    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        fields = tuple(traverser.iter_traversed_fields(config))

    with (
        TestSchemasFileGeneratorElasticFactory.yield_fixture_unpatched() as generator,
        pytest.raises(
            ValueError,
            match=r"Incompatible Elasticsearch mappings at 'choice\.shared'",
        ),
    ):
        generator.generate_schemas_content(config, fields)


def test_generate_schemas_content_collection_dynamic_templates() -> None:
    """Collect dynamic templates from annotations inside collection wrappers."""
    config = TestPtFileConfigFactory.build(models=(PtCustomElasticMapListExampleModel,))
    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        fields = tuple(traverser.iter_traversed_fields(config))

    with TestSchemasFileGeneratorElasticFactory.yield_fixture_unpatched() as generator:
        content = generator.generate_schemas_content(config, fields)

    assignments = {
        node.target.id: ast.literal_eval(node.value)
        for node in ast.parse(content).body
        if isinstance(node, ast.AnnAssign)
        and isinstance(node.target, ast.Name)
        and node.value is not None
    }
    assert assignments == {
        "PT_CUSTOM_ELASTIC_MAP_LIST_EXAMPLE_MODEL_ELASTIC_DYNAMIC_TEMPLATES": (
            {
                "custom_values_keyword": {
                    "mapping": {"type": "keyword"},
                    "path_match": "custom_values.*",
                }
            },
        ),
        "PT_CUSTOM_ELASTIC_MAP_LIST_EXAMPLE_MODEL_ELASTIC_SCHEMAS": {
            "custom_values": {"dynamic": "strict", "type": "object"}
        },
    }


def test_generate_schemas_content_multiple_models(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Emit separate schema and dynamic-template constants per non-Enum model."""
    config = TestPtFileConfigFactory.build(
        file_name="multi_model",
        models=(
            PtExampleStatusEnum,
            PtExampleModel,
            PtCustomElasticMapExampleModel,
        ),
    )
    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        fields = tuple(traverser.iter_traversed_fields(config))

    with (
        caplog.at_level(
            logging.WARNING,
            logger="pydantic_to.output_generators.schemas_generator_elastic",
        ),
        TestSchemasFileGeneratorElasticFactory.yield_fixture_unpatched() as generator,
    ):
        content = generator.generate_schemas_content(config, fields)

    assert caplog.messages == [
        (
            "Skipping top-level Enum "
            "pydantic_to_fixtures.fixture_pt_types.PtExampleStatusEnum "
            "for Elasticsearch schema generation (file_name=multi_model): "
            "top-level enums are only supported for TypeScript constant generation."
        ),
    ]

    assignments = {
        node.target.id: ast.literal_eval(node.value)
        for node in ast.parse(content).body
        if isinstance(node, ast.AnnAssign)
        and isinstance(node.target, ast.Name)
        and node.value is not None
    }
    assert assignments == {
        "PT_EXAMPLE_MODEL_ELASTIC_SCHEMAS": {
            "value": {
                "fields": {"keyword": {"ignore_above": 256, "type": "keyword"}},
                "type": "text",
            }
        },
        "PT_EXAMPLE_MODEL_ELASTIC_DYNAMIC_TEMPLATES": (),
        "PT_CUSTOM_ELASTIC_MAP_EXAMPLE_MODEL_ELASTIC_SCHEMAS": {
            "custom_values": {"dynamic": "strict", "type": "object"}
        },
        "PT_CUSTOM_ELASTIC_MAP_EXAMPLE_MODEL_ELASTIC_DYNAMIC_TEMPLATES": (
            {
                "custom_values_keyword": {
                    "mapping": {"type": "keyword"},
                    "path_match": "custom_values.*",
                }
            },
        ),
    }


def _elastic_field_schema_literal(case: PtSupportedTypeCase) -> str:
    """Match one field's JSON-as-Python fragment inside the full schemas body.

    Intentionally duplicates SchemasFileGeneratorElastic._json_dumps_as_python_literal
    so the assertion stays a substring check against generated content, without a bulky
    per-case hardcoded literal in the supported-type registry.
    """
    # Prefer stdlib json over orjson here: orjson only supports 2-space indent
    # (OPT_INDENT_2), and generated elastic schemas use indent=4.
    mapping = dict(case.elastic_mapping)
    if case.field_name == "self_model":
        mapping["properties"] = {
            "children": {"properties": {}, "type": "nested"},
            "parent": {"properties": {}, "type": "object"},
            "value": {"type": "long"},
        }
    elif case.field_name in {"typed_dict", "typed_dict_annotated", "typed_dict_list"}:
        mapping["properties"] = {"x": {"type": "long"}, "y": {"type": "long"}}
    elif case.field_name == "typed_dict_optional":
        mapping["properties"] = {
            "age": {"type": "long"},
            "inherited_optional": {"type": "long"},
            "name": {
                "fields": {"keyword": {"ignore_above": 256, "type": "keyword"}},
                "type": "text",
            },
        }
    elif case.field_name == "typed_dict_inherited":
        mapping["properties"] = {
            "age": {"type": "long"},
            "annotated_optional": {"type": "long"},
            "annotated_required": {
                "fields": {"keyword": {"ignore_above": 256, "type": "keyword"}},
                "type": "text",
            },
            "inherited_optional": {"type": "long"},
            "name": {
                "fields": {"keyword": {"ignore_above": 256, "type": "keyword"}},
                "type": "text",
            },
            "nullable": {
                "fields": {"keyword": {"ignore_above": 256, "type": "keyword"}},
                "type": "text",
            },
        }
    elif case.field_name == "discriminated_union":
        mapping["properties"] = {
            "barks": {"type": "boolean"},
            "kind": {
                "fields": {"keyword": {"ignore_above": 256, "type": "keyword"}},
                "type": "text",
            },
            "meows": {"type": "boolean"},
        }

    single_field_dump = (
        json.dumps(
            {case.field_name: mapping},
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
    config = TestPtFileConfigFactory.build_traversal_example(
        file_name="traversal_example"
    )

    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        traversed_fields = tuple(traverser.iter_traversed_fields(config))

    with TestSchemasFileGeneratorElasticFactory.yield_fixture_unpatched() as (
        schemas_file_generator
    ):
        content = schemas_file_generator.generate_schemas_content(
            config,
            traversed_fields,
        )

    assert (
        '"""Auto-generated Elasticsearch schemas for:\n'
        "- pydantic_to_fixtures.fixture_pt_types.PtTraversalExampleModel\n" in content
    )
    assert "Generated by pydantic_to\n" in content
    assert "\nDo not edit manually.\n" in content
    assert "ruff-format" not in content
    assert (
        "# Elasticsearch schemas for: "
        "pydantic_to_fixtures.fixture_pt_types.PtTraversalExampleModel\n" in content
    )
    assert (
        "# Elasticsearch dynamic templates for: "
        "pydantic_to_fixtures.fixture_pt_types.PtTraversalExampleModel\n" in content
    )
    assert "from pydantic_to" not in content
    assert "PT_TRAVERSAL_EXAMPLE_MODEL_ELASTIC_SCHEMAS: dict[str, Any] = {" in content
    assert '"count"' in content
    assert '"nested"' in content
    assert '"flag"' in content
    assert '"tags"' in content
    assert (
        "PT_TRAVERSAL_EXAMPLE_MODEL_ELASTIC_DYNAMIC_TEMPLATES: tuple[dict[str, Any], ...] = ()"
        in content
    )


def test_generate_schemas_content_custom_annotation() -> None:
    """generate_schemas_content should use consumer-defined annotation behavior."""
    config = TestPtFileConfigFactory.build(
        file_name="custom_elastic",
        models=(PtCustomElasticMapExampleModel,),
    )

    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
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

    def _supplement(context: PtFieldSupplementInput) -> Mapping[str, Any]:
        return {f"{context.field_name}_extra": {"type": "float"}}

    config = TestPtFileConfigFactory.build(
        fields_config=TestPtFieldsConfigFactory.build_minimal(
            field_supplement_func=_supplement
        )
    )

    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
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


def test_generate_schemas_content_field_supplement_mapping_proxy_and_merge() -> None:
    """generate_schemas_content should serialize MappingProxyType and merge nested properties."""

    def _supplement(context: PtFieldSupplementInput) -> Mapping[str, Any] | None:
        if context.field_name != "value":
            return None
        return {
            "nested": MappingProxyType(
                {
                    "type": "object",
                    "properties": {
                        "flag": {"type": "boolean"},
                        "extra_flag": MappingProxyType(
                            {
                                "type": "keyword",
                                "meta": [MappingProxyType({"source": "supplement"})],
                            }
                        ),
                    },
                }
            )
        }

    config = TestPtFileConfigFactory.build_traversal_example(
        file_name="traversal_merge",
        fields_config=TestPtFieldsConfigFactory.build_minimal(
            field_supplement_func=_supplement
        ),
    )

    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        traversed_fields = tuple(traverser.iter_traversed_fields(config))

    with TestSchemasFileGeneratorElasticFactory.yield_fixture_unpatched() as (
        schemas_file_generator
    ):
        content = schemas_file_generator.generate_schemas_content(
            config,
            traversed_fields,
        )

    assert '"extra_flag"' in content
    assert '"flag"' in content
    assert '"source": "supplement"' in content


def test_generate_schemas_content_non_json_serializable_supplement_raises() -> None:
    """generate_schemas_content should raise TypeError for non-JSON-serializable values."""

    def _bad_supplement(context: PtFieldSupplementInput) -> Mapping[str, Any]:
        return {f"{context.field_name}_bad": {"type": "keyword", "bad": object()}}

    config = TestPtFileConfigFactory.build(
        fields_config=TestPtFieldsConfigFactory.build_minimal(
            field_supplement_func=_bad_supplement
        )
    )

    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        traversed_fields = tuple(traverser.iter_traversed_fields(config))

    with (
        TestSchemasFileGeneratorElasticFactory.yield_fixture_unpatched() as (
            schemas_file_generator
        ),
        pytest.raises(
            TypeError, match="Object of type object is not JSON serializable"
        ),
    ):
        schemas_file_generator.generate_schemas_content(config, traversed_fields)


def test_generate_schemas_content_unmarked_dict() -> None:
    """generate_schemas_content should include field_name and type_hint in dict errors."""
    config = TestPtFileConfigFactory.build(models=(PtUnmarkedDictExampleModel,))

    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        traversed_fields = tuple(traverser.iter_traversed_fields(config))

    with (
        TestSchemasFileGeneratorElasticFactory.yield_fixture_unpatched() as (
            schemas_file_generator
        ),
        pytest.raises(
            ValueError,
            match=(
                r"field_name='scores' type_hint=dict\[str, float\].*"
                r"PtElasticFlattenedDictField"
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
    config = TestPtFileConfigFactory.build_supported_types_example()

    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        traversed_fields = tuple(traverser.iter_traversed_fields(config))

    with TestSchemasFileGeneratorElasticFactory.yield_fixture_unpatched() as (
        schemas_file_generator
    ):
        content = schemas_file_generator.generate_schemas_content(
            config, traversed_fields
        )

    assert "PT_SUPPORTED_TYPES_MODEL_ELASTIC_SCHEMAS: dict[str, Any] = {" in content
    assert (
        "SUPPORTED_TYPES_MODEL_ARBITRARY_ELASTIC_SCHEMAS: dict[str, Any] = {" in content
    )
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
    config = TestPtFileConfigFactory.build_supported_dataclass_types_example()

    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        traversed_fields = tuple(traverser.iter_traversed_fields(config))

    with TestSchemasFileGeneratorElasticFactory.yield_fixture_unpatched() as (
        schemas_file_generator
    ):
        content = schemas_file_generator.generate_schemas_content(
            config, traversed_fields
        )

    assert "PT_SUPPORTED_TYPES_DATACLASS_ELASTIC_SCHEMAS: dict[str, Any] = {" in content
    assert _elastic_field_schema_literal(case) in content


@pytest.mark.parametrize(
    "case",
    PT_SUPPORTED_DATACLASS_TYPE_CASES,
    ids=[case.field_name for case in PT_SUPPORTED_DATACLASS_TYPE_CASES],
)
def test_generate_schemas_content_supported_typed_dict_registry(
    case: PtSupportedTypeCase,
) -> None:
    """generate_schemas_content should include each TypedDict-registry field mapping."""
    config = TestPtFileConfigFactory.build_supported_typed_dict_types_example()

    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        traversed_fields = tuple(traverser.iter_traversed_fields(config))

    with TestSchemasFileGeneratorElasticFactory.yield_fixture_unpatched() as (
        schemas_file_generator
    ):
        content = schemas_file_generator.generate_schemas_content(
            config, traversed_fields
        )

    assert (
        "PT_SUPPORTED_TYPES_TYPED_DICT_ELASTIC_SCHEMAS: dict[str, Any] = {" in content
    )
    assert _elastic_field_schema_literal(case) in content


@pytest.mark.parametrize(
    ("mapping", "expected_model"),
    (
        (
            {"type": "object"},
            {"type": "object", "properties": {"flag": {"type": "boolean"}}},
        ),
        (
            {"type": "nested"},
            {"type": "nested", "properties": {"flag": {"type": "boolean"}}},
        ),
        ({"type": "flattened"}, {"type": "flattened"}),
        ({"type": "object", "enabled": False}, {"type": "object", "enabled": False}),
        (
            {
                "type": "object",
                "enabled": False,
                "properties": {"extra": {"type": "keyword"}},
            },
            {
                "type": "object",
                "enabled": False,
                "properties": {"extra": {"type": "keyword"}},
            },
        ),
        (
            {"type": "object", "properties": {"extra": {"type": "keyword"}}},
            {
                "type": "object",
                "properties": {
                    "extra": {"type": "keyword"},
                    "flag": {"type": "boolean"},
                },
            },
        ),
    ),
)
def test_generate_schemas_content_configured_model_mapping(
    mapping: dict[str, Any], expected_model: dict[str, Any]
) -> None:
    """Repeated generation should preserve configured properties and omit children for terminal mappings."""
    config = TestPtFileConfigFactory.build(
        models=(PtNullableAnnotationTypedDict,),
        elastic_config=TestPtElasticConfigFactory.build_minimal(
            default_pt_model_mapping=mapping
        ),
    )
    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        fields = tuple(traverser.iter_traversed_fields(config))

    with TestSchemasFileGeneratorElasticFactory.yield_fixture_unpatched() as generator:
        first_content = generator.generate_schemas_content(config, fields)
        second_content = generator.generate_schemas_content(config, fields)

    for content in (first_content, second_content):
        assignments = {
            node.target.id: ast.literal_eval(node.value)
            for node in ast.parse(content).body
            if isinstance(node, ast.AnnAssign)
            and isinstance(node.target, ast.Name)
            and node.value is not None
        }
        assert assignments == {
            "PT_NULLABLE_ANNOTATION_TYPED_DICT_ELASTIC_DYNAMIC_TEMPLATES": (),
            "PT_NULLABLE_ANNOTATION_TYPED_DICT_ELASTIC_SCHEMAS": {
                "mapping": {"type": "flattened"},
                "model": expected_model,
                "text": {"type": "text"},
            },
        }

    assert config.elastic_config.default_pt_model_mapping == mapping


@pytest.mark.parametrize(
    "mapping", ({"type": "flattened"}, {"type": "object", "enabled": False})
)
def test_generate_schemas_content_terminal_model_omits_child_templates(
    mapping: dict[str, Any],
) -> None:
    """Terminal structured mappings should omit child properties and dynamic templates."""
    config = TestPtFileConfigFactory.build(
        models=(PtTerminalMappingOwner,),
        elastic_config=TestPtElasticConfigFactory.build_minimal(
            default_pt_model_mapping=mapping
        ),
    )
    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        fields = tuple(traverser.iter_traversed_fields(config))

    with TestSchemasFileGeneratorElasticFactory.yield_fixture_unpatched() as generator:
        content = generator.generate_schemas_content(config, fields)

    assignments = {
        node.target.id: ast.literal_eval(node.value)
        for node in ast.parse(content).body
        if isinstance(node, ast.AnnAssign)
        and isinstance(node.target, ast.Name)
        and node.value is not None
    }
    assert assignments == {
        "PT_TERMINAL_MAPPING_OWNER_ELASTIC_DYNAMIC_TEMPLATES": (),
        "PT_TERMINAL_MAPPING_OWNER_ELASTIC_SCHEMAS": {"nested": mapping},
    }


@pytest.mark.parametrize("collection_type", ("nested", "object"))
def test_generate_schemas_content_model_collection_type(collection_type: str) -> None:
    """Configured structured collection types should preserve generated child properties."""
    config = TestPtFileConfigFactory.build_dataclass_owner_example(
        elastic_config=TestPtElasticConfigFactory.build_minimal(
            default_pt_model_collection_type=collection_type
        )
    )
    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        fields = tuple(traverser.iter_traversed_fields(config))

    with TestSchemasFileGeneratorElasticFactory.yield_fixture_unpatched() as generator:
        content = generator.generate_schemas_content(config, fields)

    assignments = {
        node.target.id: ast.literal_eval(node.value)
        for node in ast.parse(content).body
        if isinstance(node, ast.AnnAssign)
        and isinstance(node.target, ast.Name)
        and node.value is not None
    }
    assert assignments == {
        "PT_TRAVERSAL_DATACLASS_OWNER_EXAMPLE_MODEL_ELASTIC_DYNAMIC_TEMPLATES": (),
        "PT_TRAVERSAL_DATACLASS_OWNER_EXAMPLE_MODEL_ELASTIC_SCHEMAS": {
            "nested": {"type": "object", "properties": {"flag": {"type": "boolean"}}},
            "nested_list": {
                "type": collection_type,
                "properties": {"flag": {"type": "boolean"}},
            },
            "value": {
                "type": "text",
                "fields": {"keyword": {"ignore_above": 256, "type": "keyword"}},
            },
        },
    }


@pytest.mark.parametrize("json_indent", (0, 1, 2))
@pytest.mark.parametrize("sort_keys", (False, True))
def test_generate_schemas_content_json_style_and_literals(
    json_indent: int, sort_keys: bool
) -> None:
    """Preserve JSON strings while converting booleans and null inside nested arrays."""
    mapping = {
        "type": "keyword",
        "meta": {
            "zebra": [True, False, None, ": true", ": false", ": null"],
            "alpha": True,
        },
    }
    config = TestPtFileConfigFactory.build_minimal(
        elastic_config=TestPtElasticConfigFactory.build_minimal(
            default_string_mapping=mapping
        ),
        style_config=TestPtStyleConfigFactory.build_minimal(
            json_indent=json_indent, sort_keys=sort_keys
        ),
    )
    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        fields = tuple(traverser.iter_traversed_fields(config))
    with TestSchemasFileGeneratorElasticFactory.yield_fixture_unpatched() as generator:
        content = generator.generate_schemas_content(config, fields)

    assignment = next(
        node for node in ast.parse(content).body if isinstance(node, ast.AnnAssign)
    )
    assert assignment.value is not None
    assert ast.literal_eval(assignment.value) == {"value": mapping}
    assert (
        content.split(" = ", 1)[1].splitlines()[1] == " " * json_indent + '"value": {'
    )
    actual_mapping = ast.literal_eval(assignment.value)["value"]
    assert tuple(actual_mapping) == (
        ("meta", "type") if sort_keys else ("type", "meta")
    )
    assert tuple(actual_mapping["meta"]) == (
        ("alpha", "zebra") if sort_keys else ("zebra", "alpha")
    )
