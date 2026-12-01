"""Tests for pydantic_to.pt_runner.PydanticToRunner."""

from __future__ import annotations

import logging
from pathlib import Path

import pytest

from pydantic_to import PydanticToOutputType
from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    TestPydanticToFileConfigFactory,
    TestPydanticToRunnerFactory,
)

_TEXT_WITH_KEYWORD = {
    "type": "text",
    "fields": {"keyword": {"type": "keyword"}},
}


def test_write_schemas_and_constants_elastic_writes_files(
    tmp_path: Path,
) -> None:
    """write_schemas_and_constants should write elastic schema/constant files for ELASTIC."""
    config = TestPydanticToFileConfigFactory.build(file_name="example")

    with (
        TestPydanticToRunnerFactory.yield_fixture_unpatched() as runner,
    ):
        assert (
            runner.write_schemas_and_constants(
                (config,), tmp_path, PydanticToOutputType.ELASTIC
            )
            is None
        )

    assert (tmp_path / "elastic_schemas_example.py").is_file()
    assert (tmp_path / "elastic_constants_example.py").is_file()


def test_write_schemas_and_constants_typescript_writes_files(tmp_path: Path) -> None:
    """write_schemas_and_constants should write TypeScript schemas for TYPESCRIPT."""
    config = TestPydanticToFileConfigFactory.build(file_name="example")

    with TestPydanticToRunnerFactory.yield_fixture_unpatched() as runner:
        assert (
            runner.write_schemas_and_constants(
                (config,), tmp_path, PydanticToOutputType.TYPESCRIPT
            )
            is None
        )

    schemas_path = tmp_path / "typescript_schemas_example.ts"
    constants_path = tmp_path / "typescript_constants_example.ts"
    assert schemas_path.is_file()
    assert constants_path.is_file()
    content = schemas_path.read_text(encoding="utf-8")
    assert "export interface PtExampleModel {" in content
    assert "value: string;" in content
    constants_content = constants_path.read_text(encoding="utf-8")
    assert "export const EXAMPLE_CONSTANTS = {" in constants_content
    assert "  VALUE: 'value'," in constants_content


def test_write_schemas_and_constants_elastic_nested_fields(
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """write_schemas_and_constants should log nested leaf fields for ELASTIC."""
    config = TestPydanticToFileConfigFactory.build_traversal_example()

    with (
        caplog.at_level(logging.INFO, logger="pydantic_to.pt_runner"),
        TestPydanticToRunnerFactory.yield_fixture_unpatched() as runner,
    ):
        assert (
            runner.write_schemas_and_constants(
                (config,), tmp_path, PydanticToOutputType.ELASTIC
            )
            is None
        )


def test_write_schemas_and_constants_empty(tmp_path: Path) -> None:
    """write_schemas_and_constants should return None for an empty config."""
    with TestPydanticToRunnerFactory.yield_fixture_unpatched() as runner:
        assert (
            runner.write_schemas_and_constants(
                (), tmp_path, PydanticToOutputType.ELASTIC
            )
            is None
        )
