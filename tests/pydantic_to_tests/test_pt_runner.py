"""Tests for pydantic_to.pt_runner.PtRunner."""

from __future__ import annotations

import ast
import logging
import re
import runpy
from pathlib import Path
from typing import cast

import pytest
from freezegun import freeze_time

from pydantic_to import PtOutputType
from pydantic_to_fixtures.fixture_pt_types import PtStyleOrderExampleModel
from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    TestPtFileConfigFactory,
    TestPtRunnerFactory,
    TestPtStyleConfigFactory,
)

_TEXT_WITH_KEYWORD = {
    "type": "text",
    "fields": {"keyword": {"type": "keyword"}},
}


def test_generate_constants_elastic() -> None:
    """generate_constants should return elastic constants content for ELASTIC."""
    config = TestPtFileConfigFactory.build(file_name="example")

    with TestPtRunnerFactory.yield_fixture_unpatched() as runner:
        content = runner.generate_constants(config, PtOutputType.ELASTIC)

    assert (
        "class PtExampleModelElasticConstants(metaclass=_ImmutableConstantsMeta):"
        in content
    )
    assert '    VALUE: Final[str] = "value"' in content


def test_generate_constants_typescript() -> None:
    """generate_constants should return TypeScript constants content for TYPESCRIPT."""
    config = TestPtFileConfigFactory.build(file_name="example")

    with TestPtRunnerFactory.yield_fixture_unpatched() as runner:
        content = runner.generate_constants(config, PtOutputType.TYPESCRIPT)

    assert "export const PT_EXAMPLE_MODEL_CONSTANTS = Object.freeze({" in content
    assert "  VALUE: 'value'," in content
    assert "} as const);" in content


def test_generate_schemas_elastic() -> None:
    """generate_schemas should return elastic schemas content for ELASTIC."""
    config = TestPtFileConfigFactory.build(file_name="example")

    with TestPtRunnerFactory.yield_fixture_unpatched() as runner:
        content = runner.generate_schemas(config, PtOutputType.ELASTIC)

    assert "PT_EXAMPLE_MODEL_ELASTIC_SCHEMAS: dict[str, Any] = {" in content
    assert '"value"' in content


def test_generate_schemas_typescript() -> None:
    """generate_schemas should return TypeScript schemas content for TYPESCRIPT."""
    config = TestPtFileConfigFactory.build(file_name="example")

    with TestPtRunnerFactory.yield_fixture_unpatched() as runner:
        content = runner.generate_schemas(config, PtOutputType.TYPESCRIPT)

    assert "export interface PtExampleModel {" in content
    assert "value: string;" in content


def test_write_constants_elastic_writes_files(tmp_path: Path) -> None:
    """write_constants should write only elastic constant files for ELASTIC."""
    config = TestPtFileConfigFactory.build(file_name="example")

    with TestPtRunnerFactory.yield_fixture_unpatched() as runner:
        assert runner.write_constants((config,), tmp_path, PtOutputType.ELASTIC) is None

    assert not (tmp_path / "elastic_schemas_example.py").exists()
    assert (tmp_path / "elastic_constants_example.py").is_file()


def test_write_constants_typescript_writes_files(tmp_path: Path) -> None:
    """write_constants should write only TypeScript constant files for TYPESCRIPT."""
    config = TestPtFileConfigFactory.build(file_name="example")

    with TestPtRunnerFactory.yield_fixture_unpatched() as runner:
        assert (
            runner.write_constants((config,), tmp_path, PtOutputType.TYPESCRIPT) is None
        )

    schemas_path = tmp_path / "typescript_schemas_example.ts"
    constants_path = tmp_path / "typescript_constants_example.ts"
    assert not schemas_path.exists()
    assert constants_path.is_file()
    constants_content = constants_path.read_text(encoding="utf-8")
    assert (
        "export const PT_EXAMPLE_MODEL_CONSTANTS = Object.freeze({" in constants_content
    )
    assert "  VALUE: 'value'," in constants_content
    assert "} as const);" in constants_content


def test_write_constants_empty(tmp_path: Path) -> None:
    """write_constants should return None for an empty config."""
    with TestPtRunnerFactory.yield_fixture_unpatched() as runner:
        assert runner.write_constants((), tmp_path, PtOutputType.ELASTIC) is None


def test_write_schemas_elastic_writes_files(tmp_path: Path) -> None:
    """write_schemas should write only elastic schema files for ELASTIC."""
    config = TestPtFileConfigFactory.build(file_name="example")

    with TestPtRunnerFactory.yield_fixture_unpatched() as runner:
        assert runner.write_schemas((config,), tmp_path, PtOutputType.ELASTIC) is None

    assert (tmp_path / "elastic_schemas_example.py").is_file()
    assert not (tmp_path / "elastic_constants_example.py").exists()


def test_write_schemas_typescript_writes_files(tmp_path: Path) -> None:
    """write_schemas should write only TypeScript schema files for TYPESCRIPT."""
    config = TestPtFileConfigFactory.build(file_name="example")

    with TestPtRunnerFactory.yield_fixture_unpatched() as runner:
        assert (
            runner.write_schemas((config,), tmp_path, PtOutputType.TYPESCRIPT) is None
        )

    schemas_path = tmp_path / "typescript_schemas_example.ts"
    constants_path = tmp_path / "typescript_constants_example.ts"
    assert schemas_path.is_file()
    assert not constants_path.exists()
    content = schemas_path.read_text(encoding="utf-8")
    assert "export interface PtExampleModel {" in content
    assert "value: string;" in content


def test_write_schemas_elastic_nested_fields(
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """write_schemas should log nested leaf fields for ELASTIC."""
    config = TestPtFileConfigFactory.build_traversal_example()

    with (
        caplog.at_level(logging.INFO, logger="pydantic_to.pt_runner.pt_runner"),
        TestPtRunnerFactory.yield_fixture_unpatched() as runner,
    ):
        assert runner.write_schemas((config,), tmp_path, PtOutputType.ELASTIC) is None


def test_write_schemas_empty(tmp_path: Path) -> None:
    """write_schemas should return None for an empty config."""
    with TestPtRunnerFactory.yield_fixture_unpatched() as runner:
        assert runner.write_schemas((), tmp_path, PtOutputType.ELASTIC) is None


def test_unsupported_output_type_raises(tmp_path: Path) -> None:
    """generate_* and write_* should raise NotImplementedError for an unknown PtOutputType."""
    config = TestPtFileConfigFactory.build(file_name="example")
    invalid_output_type = cast("PtOutputType", "unsupported")

    with TestPtRunnerFactory.yield_fixture_unpatched() as runner:
        with pytest.raises(NotImplementedError, match="Unexpected PtOutputType"):
            runner.generate_constants(config, invalid_output_type)

        with pytest.raises(NotImplementedError, match="Unexpected PtOutputType"):
            runner.generate_schemas(config, invalid_output_type)

        with pytest.raises(NotImplementedError, match="Unexpected PtOutputType"):
            runner.write_constants((config,), tmp_path, invalid_output_type)

        with pytest.raises(NotImplementedError, match="Unexpected PtOutputType"):
            runner.write_schemas((config,), tmp_path, invalid_output_type)


@pytest.mark.parametrize("output_type", tuple(PtOutputType))
@pytest.mark.parametrize("generate_constants", (False, True))
def test_generate_content_default_is_stable_across_times(
    output_type: PtOutputType, generate_constants: bool
) -> None:
    """Unchanged schemas produce identical complete files across generation times."""
    config = TestPtFileConfigFactory.build_minimal()
    with TestPtRunnerFactory.yield_fixture_unpatched() as runner:
        generate = (
            runner.generate_constants if generate_constants else runner.generate_schemas
        )
        with freeze_time("2026-12-11 23:59:59.999999"):
            first_content = generate(config, output_type)
        with freeze_time("2026-12-12 00:00:00.000001"):
            second_content = generate(config, output_type)

    assert first_content == second_content
    assert first_content.count("Generated by pydantic_to\n") == 1


@pytest.mark.parametrize("output_type", tuple(PtOutputType))
@pytest.mark.parametrize("generate_constants", (False, True))
def test_generate_content_opt_in_timestamp(
    output_type: PtOutputType, generate_constants: bool
) -> None:
    """Timestamps remain available explicitly for consumers that want provenance."""
    config = TestPtFileConfigFactory.build_minimal(
        style_config=TestPtStyleConfigFactory.build_minimal(
            write_generated_timestamps=True
        )
    )
    with TestPtRunnerFactory.yield_fixture_unpatched() as runner:
        generate = (
            runner.generate_constants if generate_constants else runner.generate_schemas
        )
        with freeze_time("2026-12-11 23:59:59.999999"):
            content = generate(config, output_type)

    assert (
        content.count("Generated by pydantic_to on 2026-12-11 23:59:59.999999+00:00\n")
        == 1
    )


@pytest.mark.parametrize("sort_keys", (False, True))
@pytest.mark.parametrize("output_type", tuple(PtOutputType))
@pytest.mark.parametrize("generate_constants", (False, True))
def test_generate_content_sort_keys(
    sort_keys: bool, output_type: PtOutputType, generate_constants: bool
) -> None:
    """One style toggle controls declaration order across schemas and constants."""
    config = TestPtFileConfigFactory.build_minimal(
        models=(PtStyleOrderExampleModel,),
        style_config=TestPtStyleConfigFactory.build_minimal(sort_keys=sort_keys),
    )
    with TestPtRunnerFactory.yield_fixture_unpatched() as runner:
        generate = (
            runner.generate_constants if generate_constants else runner.generate_schemas
        )
        content = generate(config, output_type)

    expected_names: tuple[str, ...] = (
        ("alpha", "zebra") if sort_keys else ("zebra", "alpha")
    )
    if generate_constants:
        expected_names = tuple(name.upper() for name in expected_names)
        pattern = (
            r"^    ([A-Z]+): Final"
            if output_type in (PtOutputType.ELASTIC, PtOutputType.PYARROW)
            else r"^  ([A-Z]+):"
        )
        actual_names = tuple(re.findall(pattern, content, flags=re.MULTILINE))
    elif output_type is PtOutputType.PYARROW:
        actual_names = tuple(re.findall(r"pa\.field\(['\"]([a-z]+)['\"]", content))
    elif output_type is PtOutputType.ELASTIC:
        assignment = next(
            node for node in ast.parse(content).body if isinstance(node, ast.AnnAssign)
        )
        assert assignment.value is not None
        actual_names = tuple(ast.literal_eval(assignment.value))
    else:
        actual_names = tuple(re.findall(r"^  ([a-z]+):", content, flags=re.MULTILINE))

    assert actual_names == expected_names


def test_generate_schemas_pyarrow() -> None:
    """The public runner renders executable PyArrow schema source."""
    config = TestPtFileConfigFactory.build_minimal(file_name="example")
    with TestPtRunnerFactory.yield_fixture_unpatched() as runner:
        content = runner.generate_schemas(config, PtOutputType.PYARROW)

    ast.parse(content)
    assert "import pyarrow as pa" in content
    assert "PT_EXAMPLE_MODEL_PYARROW_SCHEMAS" in content
    assert "pa.string()" in content


def test_generate_constants_pyarrow(tmp_path: Path) -> None:
    """PyArrow constants use immutable Python namespaces like Elasticsearch."""
    config = TestPtFileConfigFactory.build_minimal(file_name="example")
    with TestPtRunnerFactory.yield_fixture_unpatched() as runner:
        content = runner.generate_constants(config, PtOutputType.PYARROW)

    constants_path = tmp_path / "generated_pyarrow_constants.py"
    constants_path.write_text(content, encoding="utf-8")
    namespace = runpy.run_path(str(constants_path))
    constants = namespace["PtExampleModelPyArrowConstants"]
    assert constants.VALUE == "value"
    with pytest.raises(AttributeError, match="immutable"):
        constants.VALUE = "changed"


@pytest.mark.parametrize("constants", (False, True))
def test_write_pyarrow_files(tmp_path: Path, constants: bool) -> None:
    """PyArrow writers use the standard backend-prefixed Python filenames."""
    config = TestPtFileConfigFactory.build_minimal(file_name="example")
    with TestPtRunnerFactory.yield_fixture_unpatched() as runner:
        write = runner.write_constants if constants else runner.write_schemas
        assert write((config,), tmp_path, PtOutputType.PYARROW) is None

    kind = "constants" if constants else "schemas"
    path = tmp_path / f"pyarrow_{kind}_example.py"
    ast.parse(path.read_text(encoding="utf-8"))
    assert len(tuple(tmp_path.iterdir())) == 1
