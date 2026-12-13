"""Tests for pydantic_to_demo.cmd.gen_excessive_demo_pyarrow_schemas."""

from __future__ import annotations

import runpy
from pathlib import Path

import pyarrow as pa

from pydantic_to_demo_fixtures.pydantic_to_demo_fixture_factories import (
    TestGenerateExcessivePyArrowSchemasCommandFactory,
    normalize_generated_timestamp,
)


def test_generate_excessive_pyarrow_schemas_writes_exact_expected_files(
    tmp_path: Path,
) -> None:
    """generate_excessive_pyarrow_schemas should match committed exact-output fixtures."""
    expected_dir = (
        TestGenerateExcessivePyArrowSchemasCommandFactory.expected_demo_schemas_dir()
    )
    expected_files = (
        TestGenerateExcessivePyArrowSchemasCommandFactory.expected_demo_files()
    )

    with (
        TestGenerateExcessivePyArrowSchemasCommandFactory.yield_fixture_unpatched() as cmd
    ):
        assert cmd.generate_excessive_pyarrow_schemas(output_dir=tmp_path) is None

    generated_names = {path.name for path in tmp_path.iterdir() if path.is_file()}
    assert generated_names == expected_files

    for fname in sorted(expected_files):
        assert normalize_generated_timestamp(
            (tmp_path / fname).read_text(encoding="utf-8")
        ) == normalize_generated_timestamp(
            (expected_dir / fname).read_text(encoding="utf-8")
        )

    namespace = runpy.run_path(str(tmp_path / "pyarrow_schemas_excessive_demo.py"))
    schemas = [value for value in namespace.values() if isinstance(value, pa.Schema)]
    assert schemas
