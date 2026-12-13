"""Tests for pydantic_to.output_writers.output_writer_pyarrow.OutputWriterPyArrow."""

from __future__ import annotations

import ast
from pathlib import Path

from pydantic_to.pt_config import (
    PtConstantsOutputFileNameInput,
    PtSchemasOutputFileNameInput,
)
from pydantic_to.utils.model_traverser import PtModelTraverser
from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    TestOutputWriterPyArrowFactory,
    TestPtConstantsConfigFactory,
    TestPtFileConfigFactory,
    TestPtModelTraverserFactory,
    TestPtSchemasConfigFactory,
)


def test_write_constants(tmp_path: Path) -> None:
    """write_constants should emit only the constants file from traversed fields."""
    config = TestPtFileConfigFactory.build_traversal_example()
    traversed_fields = tuple(PtModelTraverser().iter_traversed_fields(config))

    with TestOutputWriterPyArrowFactory.yield_fixture_unpatched() as writer:
        assert writer.write_constants(config, tmp_path, traversed_fields) is None

    assert not (tmp_path / "pyarrow_schemas_traversal_example.py").exists()
    constants_content = (tmp_path / "pyarrow_constants_traversal_example.py").read_text(
        encoding="utf-8"
    )
    assert (
        "class PtTraversalExampleModelPyArrowConstants(metaclass=_ImmutableConstantsMeta):"
        in constants_content
    )
    assert '    NESTED__FLAG: Final[str] = "nested.flag"' in constants_content


def test_write_schemas(tmp_path: Path) -> None:
    """write_schemas should emit only the schemas file from traversed fields."""
    config = TestPtFileConfigFactory.build_traversal_example()
    traversed_fields = tuple(PtModelTraverser().iter_traversed_fields(config))

    with TestOutputWriterPyArrowFactory.yield_fixture_unpatched() as writer:
        assert writer.write_schemas(config, tmp_path, traversed_fields) is None

    assert not (tmp_path / "pyarrow_constants_traversal_example.py").exists()
    content = (tmp_path / "pyarrow_schemas_traversal_example.py").read_text(
        encoding="utf-8"
    )
    content = ast.unparse(ast.parse(content))
    assert "from pydantic_to" not in content
    assert (
        "PT_TRAVERSAL_EXAMPLE_MODEL_PYARROW_SCHEMAS: pa.Schema = pa.schema((" in content
    )
    assert "'count'" in content
    assert "'nested'" in content
    assert "'flag'" in content
    assert "'tags'" in content


def test_write_constants_custom_output_file_name(tmp_path: Path) -> None:
    """Pass the full output context to filename customization callbacks."""
    contexts: list[PtConstantsOutputFileNameInput] = []

    def _custom_file_name(context: PtConstantsOutputFileNameInput) -> str:
        contexts.append(context)
        return f"custom_{context.file_name}_{context.output_type}{context.output_file_extension}"

    config = TestPtFileConfigFactory.build_traversal_example(
        constants_config=TestPtConstantsConfigFactory.build_minimal(
            output_file_name_func=_custom_file_name
        )
    )
    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        traversed_fields = tuple(traverser.iter_traversed_fields(config))

    with TestOutputWriterPyArrowFactory.yield_fixture_unpatched() as writer:
        assert writer.write_constants(config, tmp_path, traversed_fields) is None

    assert tuple(path.name for path in tmp_path.iterdir()) == (
        "custom_traversal_example_pyarrow.py",
    )
    assert [context.model_dump() for context in contexts] == [
        {
            "file_name": "traversal_example",
            "output_file_extension": ".py",
            "output_type": "pyarrow",
        }
    ]


def test_write_schemas_custom_output_file_name(tmp_path: Path) -> None:
    """Pass the full output context to filename customization callbacks."""
    contexts: list[PtSchemasOutputFileNameInput] = []

    def _custom_file_name(context: PtSchemasOutputFileNameInput) -> str:
        contexts.append(context)
        return f"custom_{context.file_name}_{context.output_type}{context.output_file_extension}"

    config = TestPtFileConfigFactory.build_traversal_example(
        schemas_config=TestPtSchemasConfigFactory.build_minimal(
            output_file_name_func=_custom_file_name
        )
    )
    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        traversed_fields = tuple(traverser.iter_traversed_fields(config))

    with TestOutputWriterPyArrowFactory.yield_fixture_unpatched() as writer:
        assert writer.write_schemas(config, tmp_path, traversed_fields) is None

    assert tuple(path.name for path in tmp_path.iterdir()) == (
        "custom_traversal_example_pyarrow.py",
    )
    assert [context.model_dump() for context in contexts] == [
        {
            "file_name": "traversal_example",
            "output_file_extension": ".py",
            "output_type": "pyarrow",
        }
    ]
