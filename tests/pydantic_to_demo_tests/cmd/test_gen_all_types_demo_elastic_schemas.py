"""Tests for pydantic_to_demo.cmd.gen_all_types_demo_elastic_schemas."""

from __future__ import annotations

from pathlib import Path

from pydantic_to_demo_fixtures.pydantic_to_demo_fixture_factories import (
    TestGenerateAllTypesElasticSchemasCommandFactory,
    normalize_generated_timestamp,
)


def test_generate_all_types_elastic_schemas_writes_exact_expected_files(
    tmp_path: Path,
) -> None:
    """generate_all_types_elastic_schemas should match committed exact-output fixtures."""
    expected_dir = (
        TestGenerateAllTypesElasticSchemasCommandFactory.expected_demo_schemas_dir()
    )
    expected_files = (
        TestGenerateAllTypesElasticSchemasCommandFactory.expected_demo_files()
    )

    with (
        TestGenerateAllTypesElasticSchemasCommandFactory.yield_fixture_unpatched() as cmd
    ):
        assert cmd.generate_all_types_elastic_schemas(output_dir=tmp_path) is None

    generated_names = {path.name for path in tmp_path.iterdir() if path.is_file()}
    assert generated_names == expected_files

    for fname in sorted(expected_files):
        assert normalize_generated_timestamp(
            (tmp_path / fname).read_text(encoding="utf-8")
        ) == normalize_generated_timestamp(
            (expected_dir / fname).read_text(encoding="utf-8")
        )
