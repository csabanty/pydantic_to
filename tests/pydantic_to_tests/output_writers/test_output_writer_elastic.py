"""Tests for pydantic_to.output_writers.output_writer_elastic.OutputWriterElastic."""

from __future__ import annotations

from pathlib import Path

from pydantic_to.pydantic_model_traverser import PydanticModelTraverser
from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    TestOutputWriterElasticFactory,
    TestPydanticToFileConfigFactory,
)


def test_write_schemas_and_constants_writes_schemas_from_traversed_fields(
    tmp_path: Path,
) -> None:
    """write_schemas_and_constants should emit nested schemas from traversed fields."""
    config = TestPydanticToFileConfigFactory.build_traversal_example()
    traversed_fields = tuple(PydanticModelTraverser().iter_traversed_fields(config))

    with TestOutputWriterElasticFactory.yield_fixture_unpatched() as writer:
        assert (
            writer.write_schemas_and_constants(config, tmp_path, traversed_fields)
            is None
        )

    content = (tmp_path / "elastic_schemas_traversal_example.py").read_text(
        encoding="utf-8"
    )
    assert (
        "from pydantic_to.type_annotations import PydanticToElasticMapping" in content
    )
    assert "TRAVERSAL_EXAMPLE_SCHEMAS: PydanticToElasticMapping = (" in content
    assert '"count"' in content
    assert '"nested"' in content
    assert '"flag"' in content
    assert '"tags"' in content

    constants_content = (tmp_path / "elastic_constants_traversal_example.py").read_text(
        encoding="utf-8"
    )
    assert "class TRAVERSAL_EXAMPLE_CONSTANTS:" in constants_content
    assert '    NESTED__FLAG = "nested.flag"' in constants_content
