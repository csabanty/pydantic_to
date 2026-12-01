"""Tests for pydantic_to.output_writers.output_writer_typescript.OutputWriterTypescript."""

from __future__ import annotations

from pathlib import Path

from pydantic_to.pydantic_model_traverser import PydanticModelTraverser
from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    TestOutputWriterTypescriptFactory,
    TestPydanticToFileConfigFactory,
)


def test_write_schemas_and_constants_writes_schemas_from_traversed_fields(
    tmp_path: Path,
) -> None:
    """write_schemas_and_constants should emit nested schemas from traversed fields."""
    config = TestPydanticToFileConfigFactory.build_traversal_example()
    traversed_fields = tuple(PydanticModelTraverser().iter_traversed_fields(config))

    with TestOutputWriterTypescriptFactory.yield_fixture_unpatched() as writer:
        assert (
            writer.write_schemas_and_constants(config, tmp_path, traversed_fields)
            is None
        )

    content = (tmp_path / "typescript_schemas_traversal_example.ts").read_text(
        encoding="utf-8"
    )
    assert "export interface PtNestedExampleModel {" in content
    assert "export interface PtTraversalExampleModel {" in content
    assert "flag: boolean;" in content
    assert "count?: number;" in content
    assert "nested: PtNestedExampleModel;" in content
    assert "tags: string[];" in content

    constants_content = (
        tmp_path / "typescript_constants_traversal_example.ts"
    ).read_text(encoding="utf-8")
    assert "export const TRAVERSAL_EXAMPLE_CONSTANTS = {" in constants_content
    assert "  NESTED__FLAG: 'nested.flag'," in constants_content
