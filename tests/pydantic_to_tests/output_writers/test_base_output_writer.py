"""Tests for pydantic_to.output_writers.base_output_writer.BaseOutputWriter."""

from __future__ import annotations

from collections.abc import Sequence
from contextlib import AbstractContextManager, nullcontext
from functools import cached_property
from pathlib import Path

from pydantic_to.dtos.internal_dtos import PtTraversedField
from pydantic_to.dtos.pt_config import PydanticToFileConfig, PydanticToOutputType
from pydantic_to.output_generators.base_constants_generator import (
    BaseConstantsGenerator,
)
from pydantic_to.output_generators.base_schemas_generator import BaseSchemasGenerator
from pydantic_to.output_writers.base_output_writer import BaseOutputWriter
from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    TestPydanticToFileConfigFactory,
)

_FAKE_CONSTANTS_CONTENT = "FAKE_CONSTANTS_CONTENT"
_FAKE_SCHEMAS_CONTENT = "FAKE_SCHEMAS_CONTENT"


class _FakeConstantsGenerator(BaseConstantsGenerator):
    """Minimal constants generator that returns fixed content for base writer tests."""

    def generate_constants_content(
        self,
        config: PydanticToFileConfig,
        traversed_fields: Sequence[PtTraversedField],
    ) -> str:
        """Return fixed constants content."""
        return _FAKE_CONSTANTS_CONTENT


class _FakeSchemasGenerator(BaseSchemasGenerator):
    """Minimal schemas generator that returns fixed content for base writer tests."""

    def generate_schemas_content(
        self,
        config: PydanticToFileConfig,
        traversed_fields: Sequence[PtTraversedField],
    ) -> str:
        """Return fixed schemas content."""
        return _FAKE_SCHEMAS_CONTENT


class _FakeBaseOutputWriter(BaseOutputWriter):
    """Thin BaseOutputWriter subclass for exercising write_schemas_and_constants."""

    _constants_generator = cached_property(lambda self: _FakeConstantsGenerator())
    _output_file_extension = cached_property(lambda self: ".txt")
    _schemas_generator = cached_property(lambda self: _FakeSchemasGenerator())
    output_type = cached_property(lambda self: PydanticToOutputType.TYPESCRIPT)


class TestBaseOutputWriterFactory:
    """Build a small concrete BaseOutputWriter fake for this module only."""

    @classmethod
    def yield_fixture_unpatched(cls) -> AbstractContextManager[_FakeBaseOutputWriter]:
        """Yield :class:`_FakeBaseOutputWriter` with stubbed generators."""
        return nullcontext(_FakeBaseOutputWriter())


def test_write_schemas_and_constants_writes_schemas_and_constants(
    tmp_path: Path,
) -> None:
    """write_schemas_and_constants should write both files when both flags are set."""
    config = TestPydanticToFileConfigFactory.build(file_name="base_writer_example")

    with TestBaseOutputWriterFactory.yield_fixture_unpatched() as writer:
        assert writer.write_schemas_and_constants(config, tmp_path, ()) is None

    schemas_path = tmp_path / "typescript_schemas_base_writer_example.txt"
    constants_path = tmp_path / "typescript_constants_base_writer_example.txt"
    assert schemas_path.read_text(encoding="utf-8") == _FAKE_SCHEMAS_CONTENT
    assert constants_path.read_text(encoding="utf-8") == _FAKE_CONSTANTS_CONTENT


def test_write_schemas_and_constants_skips_when_both_flags_false(
    tmp_path: Path,
) -> None:
    """write_schemas_and_constants should no-op when schemas and constants are off."""
    config = TestPydanticToFileConfigFactory.build(
        file_name="base_writer_skip",
        write_constants=False,
        write_schemas=False,
    )

    with TestBaseOutputWriterFactory.yield_fixture_unpatched() as writer:
        assert writer.write_schemas_and_constants(config, tmp_path, ()) is None

    assert list(tmp_path.iterdir()) == []
