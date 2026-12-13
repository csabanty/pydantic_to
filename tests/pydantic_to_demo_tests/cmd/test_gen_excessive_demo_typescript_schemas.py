"""Tests for pydantic_to_demo.cmd.gen_excessive_demo_typescript_schemas."""

from __future__ import annotations

from pathlib import Path

from pydantic_to_demo_fixtures.pydantic_to_demo_fixture_factories import (
    TestGenerateExcessiveTypeScriptSchemasCommandFactory,
    normalize_generated_timestamp,
)


def test_generate_excessive_typescript_schemas_writes_exact_expected_files(
    tmp_path: Path,
) -> None:
    """generate_excessive_typescript_schemas should match committed exact-output fixtures."""
    expected_dir = (
        TestGenerateExcessiveTypeScriptSchemasCommandFactory.expected_demo_schemas_dir()
    )
    expected_files = (
        TestGenerateExcessiveTypeScriptSchemasCommandFactory.expected_demo_files()
    )

    with (
        TestGenerateExcessiveTypeScriptSchemasCommandFactory.yield_fixture_unpatched() as cmd
    ):
        assert cmd.generate_excessive_typescript_schemas(output_dir=tmp_path) is None

    generated_names = {path.name for path in tmp_path.iterdir() if path.is_file()}
    assert generated_names == expected_files

    for fname in sorted(expected_files):
        assert normalize_generated_timestamp(
            (tmp_path / fname).read_text(encoding="utf-8")
        ) == normalize_generated_timestamp(
            (expected_dir / fname).read_text(encoding="utf-8")
        )
