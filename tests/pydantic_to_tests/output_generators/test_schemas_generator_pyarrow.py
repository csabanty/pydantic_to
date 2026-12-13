"""Tests for executable PyArrow schema generation."""

from __future__ import annotations

import ast
import importlib
import importlib.util
from collections.abc import Mapping
from pathlib import Path
from typing import Annotated, Any

import pytest

from pydantic_to.dtos.internal_dtos import PtType
from pydantic_to.pt_config import PtFieldSupplementInput
from pydantic_to.pt_custom_annotations import PtPyArrowLargeStringField
from pydantic_to_fixtures.fixture_pt_types import (
    PtExampleModel,
    PtExampleStatusEnum,
    PtSelfReferencingExampleModel,
    PtStyleOrderExampleModel,
    PtTraversalDataclassOwnerExampleModel,
    PtTraversalExampleModel,
)
from pydantic_to_fixtures.pt_supported_type_cases import (
    PT_SUPPORTED_DATACLASS_TYPE_CASES,
    PT_SUPPORTED_TYPE_CASES,
    PtSupportedTypeCase,
)
from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    TestPtFieldsConfigFactory,
    TestPtFileConfigFactory,
    TestPtModelTraverserFactory,
    TestPtPyArrowConfigFactory,
    TestPtStyleConfigFactory,
    TestPtTraversedFieldFactory,
    TestSchemasFileGeneratorPyArrowFactory,
)


def test_generate_schemas_content_nested_and_nullable() -> None:
    """Generate native schema/struct/list constructors with field nullability."""
    config = TestPtFileConfigFactory.build(models=(PtTraversalExampleModel,))
    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        fields = tuple(traverser.iter_traversed_fields(config))
    with TestSchemasFileGeneratorPyArrowFactory.yield_fixture_unpatched() as generator:
        content = generator.generate_schemas_content(config, fields)
    content = ast.unparse(ast.parse(content))
    assert "import pyarrow as pa" in content
    assert (
        "PT_TRAVERSAL_EXAMPLE_MODEL_PYARROW_SCHEMAS: pa.Schema = pa.schema((" in content
    )
    assert "pa.field('count', pa.int64(), nullable=True)" in content
    assert (
        "pa.field('nested', pa.struct(list(PT_NESTED_EXAMPLE_MODEL_PYARROW_SCHEMAS)), nullable=False)"
        in content
    )
    assert "pa.field('value', pa.string(), nullable=False)" in content
    assert "pa.list_(" in content
    assert "from pydantic_to" not in content


@pytest.mark.parametrize("sort_keys", (False, True))
def test_generate_schemas_content_field_order(sort_keys: bool) -> None:
    """Honor the shared sort_keys option for schema fields."""
    config = TestPtFileConfigFactory.build(
        models=(PtStyleOrderExampleModel,),
        style_config=TestPtStyleConfigFactory.build_minimal(sort_keys=sort_keys),
    )
    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        fields = tuple(traverser.iter_traversed_fields(config))
    with TestSchemasFileGeneratorPyArrowFactory.yield_fixture_unpatched() as generator:
        content = generator.generate_schemas_content(config, fields)
    content = ast.unparse(ast.parse(content))
    assert (content.index("'alpha'") < content.index("'zebra'")) is sort_keys


def test_generate_schemas_content_dataclass() -> None:
    """Nested dataclasses expand into the same structs as Pydantic models."""
    config = TestPtFileConfigFactory.build(
        models=(PtTraversalDataclassOwnerExampleModel,)
    )
    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        fields = tuple(traverser.iter_traversed_fields(config))
    with TestSchemasFileGeneratorPyArrowFactory.yield_fixture_unpatched() as generator:
        content = generator.generate_schemas_content(config, fields)
    content = ast.unparse(ast.parse(content))
    assert content.count("pa.field('flag', pa.bool_(), nullable=False)") == 1


def test_generate_schemas_content_supplements() -> None:
    """Add configured sibling type expressions to the schema."""
    config = TestPtFileConfigFactory.build(
        models=(PtExampleModel,),
        fields_config=TestPtFieldsConfigFactory.build_minimal(
            field_supplement_func=_supplement_pyarrow_string,
        ),
    )
    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        fields = tuple(traverser.iter_traversed_fields(config))
    with TestSchemasFileGeneratorPyArrowFactory.yield_fixture_unpatched() as generator:
        content = generator.generate_schemas_content(config, fields)
    content = ast.unparse(ast.parse(content))
    assert "pa.field('value_string', pa.string())" in content


def test_generate_schemas_content_invalid_supplements() -> None:
    """Reject mappings for formats other than PyArrow with a clear error."""
    config = TestPtFileConfigFactory.build(
        fields_config=TestPtFieldsConfigFactory.build_minimal(
            field_supplement_func=_supplement_pyarrow_invalid,
        ),
    )
    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        fields = tuple(traverser.iter_traversed_fields(config))
    with (
        TestSchemasFileGeneratorPyArrowFactory.yield_fixture_unpatched() as generator,
        pytest.raises(
            TypeError, match="PyArrow field supplements must be Python type expressions"
        ),
    ):
        generator.generate_schemas_content(config, fields)


def test_generate_schemas_content_skips_top_level_enums() -> None:
    """Top-level enums contribute no schema or runtime model imports."""
    config = TestPtFileConfigFactory.build(models=(PtExampleStatusEnum,))
    with TestSchemasFileGeneratorPyArrowFactory.yield_fixture_unpatched() as generator:
        content = generator.generate_schemas_content(config, ())
    content = ast.unparse(ast.parse(content))
    assert "_PYARROW_SCHEMAS" not in content


@pytest.mark.parametrize(
    "case",
    PT_SUPPORTED_TYPE_CASES + PT_SUPPORTED_DATACLASS_TYPE_CASES,
    ids=lambda case: case.field_name,
)
def test_generate_schemas_content_supported_types(
    case: PtSupportedTypeCase, tmp_path: Path
) -> None:
    """Every shared supported type case generates valid Python schema source."""
    config = TestPtFileConfigFactory.build(models=(PtExampleModel,))
    fields = (
        TestPtTraversedFieldFactory.build_minimal(
            field_name=case.field_name,
            field_path=case.field_name,
            model_name="PtExampleModel",
            root_model_name="PtExampleModel",
            type_hint=case.python_type,
            pt_type=case.pt_type,
        ),
    )
    with TestSchemasFileGeneratorPyArrowFactory.yield_fixture_unpatched() as generator:
        content = generator.generate_schemas_content(config, fields)
    content = ast.unparse(ast.parse(content))
    assert f"pa.field({case.field_name!r}," in content
    module_path = tmp_path / "generated_supported_pyarrow_schema.py"
    module_path.write_text(content, encoding="utf-8")
    spec = importlib.util.spec_from_file_location(
        "generated_supported_pyarrow_schema", module_path
    )
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.PT_EXAMPLE_MODEL_PYARROW_SCHEMAS.names == [case.field_name]


def test_generate_schemas_content_runtime(tmp_path: Path) -> None:
    """Import generated source and use its schema to construct a real Arrow table."""
    pa = importlib.import_module("pyarrow")
    config = TestPtFileConfigFactory.build(models=(PtTraversalExampleModel,))
    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        fields = tuple(traverser.iter_traversed_fields(config))
    with TestSchemasFileGeneratorPyArrowFactory.yield_fixture_unpatched() as generator:
        content = generator.generate_schemas_content(config, fields)
    module_path = tmp_path / "generated_pyarrow_schema.py"
    module_path.write_text(content, encoding="utf-8")
    spec = importlib.util.spec_from_file_location(
        "generated_pyarrow_schema", module_path
    )
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    schema = module.PT_TRAVERSAL_EXAMPLE_MODEL_PYARROW_SCHEMAS
    assert schema == pa.schema(
        [
            pa.field("count", pa.int64(), nullable=True),
            pa.field(
                "nested",
                pa.struct([pa.field("flag", pa.bool_(), nullable=False)]),
                nullable=False,
            ),
            pa.field(
                "tags",
                pa.list_(pa.field("item", pa.string(), nullable=False)),
                nullable=False,
            ),
            pa.field("value", pa.string(), nullable=False),
        ]
    )
    table = pa.Table.from_pylist(
        [{"count": None, "nested": {"flag": True}, "tags": ["a"], "value": "x"}],
        schema=schema,
    )
    assert table.to_pylist() == [
        {"count": None, "nested": {"flag": True}, "tags": ["a"], "value": "x"}
    ]


def test_generate_schemas_content_rejects_recursive_models() -> None:
    """Arrow cannot represent a recursively defined struct without an override."""
    config = TestPtFileConfigFactory.build(models=(PtSelfReferencingExampleModel,))
    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        fields = tuple(traverser.iter_traversed_fields(config))
    with (
        TestSchemasFileGeneratorPyArrowFactory.yield_fixture_unpatched() as generator,
        pytest.raises(ValueError, match="Recursive PyArrow model is unsupported"),
    ):
        generator.generate_schemas_content(config, fields)


def test_generate_schemas_content_annotation_error_context() -> None:
    """Expose the field name alongside an invalid custom annotation error."""
    config = TestPtFileConfigFactory.build(models=(PtExampleModel,))
    fields = (
        TestPtTraversedFieldFactory.build_minimal(
            field_name="value",
            field_path="value",
            model_name="PtExampleModel",
            root_model_name="PtExampleModel",
            pt_type=PtType.INT,
            type_hint=Annotated[int, PtPyArrowLargeStringField],
        ),
    )
    with (
        TestSchemasFileGeneratorPyArrowFactory.yield_fixture_unpatched() as generator,
        pytest.raises(
            TypeError, match=r"field_name='value'.*PtPyArrowLargeStringField"
        ),
    ):
        generator.generate_schemas_content(config, fields)


@pytest.mark.parametrize("supplemented_fields", (None, {}))
def test_generate_schemas_content_empty_supplements(
    supplemented_fields: dict[str, str] | None,
) -> None:
    """A supplement callback may leave a field without additional siblings."""

    def _supplement(_context: PtFieldSupplementInput) -> dict[str, str] | None:
        return supplemented_fields

    config = TestPtFileConfigFactory.build(
        models=(PtExampleModel,),
        fields_config=TestPtFieldsConfigFactory.build_minimal(
            field_supplement_func=_supplement,
        ),
    )
    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        fields = tuple(traverser.iter_traversed_fields(config))
    with TestSchemasFileGeneratorPyArrowFactory.yield_fixture_unpatched() as generator:
        content = generator.generate_schemas_content(config, fields)

    content = ast.unparse(ast.parse(content))
    assert "pa.field('value', pa.string(), nullable=False)" in content
    assert content.count("pa.field(") == 1


def test_generate_schemas_content_no_included_fields() -> None:
    """A model without included fields still produces an importable empty schema."""
    config = TestPtFileConfigFactory.build(models=(PtExampleModel,))
    with TestSchemasFileGeneratorPyArrowFactory.yield_fixture_unpatched() as generator:
        content = generator.generate_schemas_content(config, ())

    content = ast.unparse(ast.parse(content))
    assert "PT_EXAMPLE_MODEL_PYARROW_SCHEMAS: pa.Schema = pa.schema(())" in content


def _supplement_pyarrow_string(context: PtFieldSupplementInput) -> Mapping[str, Any]:
    """Add a nullable string sibling for every field."""
    return {f"{context.field_name}_string": "pa.string()"}


def _supplement_pyarrow_invalid(context: PtFieldSupplementInput) -> Mapping[str, Any]:
    """Return a mapping unsupported by PyArrow schema generation."""
    return {f"{context.field_name}_invalid": {"type": "string"}}


def test_generate_schemas_content_dependency_order_and_deduplication() -> None:
    """Emit a shared nested schema once, before both the object and list references."""
    config = TestPtFileConfigFactory.build(
        models=(PtTraversalDataclassOwnerExampleModel,)
    )
    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        fields = tuple(traverser.iter_traversed_fields(config))
    with TestSchemasFileGeneratorPyArrowFactory.yield_fixture_unpatched() as generator:
        content = generator.generate_schemas_content(config, fields)

    nested = "PT_NESTED_EXAMPLE_DATACLASS_PYARROW_SCHEMAS: pa.Schema ="
    owner = "PT_TRAVERSAL_DATACLASS_OWNER_EXAMPLE_MODEL_PYARROW_SCHEMAS: pa.Schema ="
    assert content.count(nested) == 1
    assert content.index(nested) < content.index(owner)
    assert (
        content.count("pa.struct(list(PT_NESTED_EXAMPLE_DATACLASS_PYARROW_SCHEMAS))")
        == 2
    )


def test_generate_schemas_content_cached_converter_keeps_configs_separate() -> None:
    """A storage override removes recursive dependencies without affecting later calls."""
    config = TestPtFileConfigFactory.build(models=(PtSelfReferencingExampleModel,))
    overridden_config = config.model_copy(
        update={
            "pyarrow_config": TestPtPyArrowConfigFactory.build_minimal(
                default_pt_model_type="pa.string()",
            ),
        }
    )
    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        fields = tuple(traverser.iter_traversed_fields(config))
    with TestSchemasFileGeneratorPyArrowFactory.yield_fixture_unpatched() as generator:
        content = generator.generate_schemas_content(overridden_config, fields)
        assert "pa.struct(" not in content
        assert "pa.string()" in content
        with pytest.raises(ValueError, match="Recursive PyArrow model is unsupported"):
            generator.generate_schemas_content(config, fields)
        assert generator.generate_schemas_content(overridden_config, fields) == content
