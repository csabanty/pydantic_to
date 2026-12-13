"""Tests for pydantic_to.output_writers.base_output_writer.BaseOutputWriter."""

from __future__ import annotations

from collections.abc import Sequence
from contextlib import AbstractContextManager, nullcontext
from functools import cached_property
from pathlib import Path

import pytest

from pydantic_to.dtos.internal_dtos import PtTraversedField
from pydantic_to.output_generators.base_constants_generator import (
    BaseConstantsGenerator,
)
from pydantic_to.output_generators.base_schemas_generator import BaseSchemasGenerator
from pydantic_to.output_writers.base_output_writer import BaseOutputWriter
from pydantic_to.pt_config.pt_config import PtFileConfig, PtOutputType
from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    TestPtFileConfigFactory,
)

_FAKE_CONSTANTS_CONTENT = "FAKE_CONSTANTS_CONTENT"
_FAKE_SCHEMAS_CONTENT = "FAKE_SCHEMAS_CONTENT"


class _FakeConstantsGenerator(BaseConstantsGenerator):
    """Minimal constants generator that returns fixed content for base writer tests."""

    def generate_constants_content(
        self,
        config: PtFileConfig,
        traversed_fields: Sequence[PtTraversedField],
    ) -> str:
        """Return fixed constants content."""
        return _FAKE_CONSTANTS_CONTENT


class _FakeSchemasGenerator(BaseSchemasGenerator):
    """Minimal schemas generator that returns fixed content for base writer tests."""

    def generate_schemas_content(
        self,
        config: PtFileConfig,
        traversed_fields: Sequence[PtTraversedField],
    ) -> str:
        """Return fixed schemas content."""
        return _FAKE_SCHEMAS_CONTENT


class _FakeBaseOutputWriter(BaseOutputWriter):
    """Thin BaseOutputWriter subclass for exercising BaseOutputWriter methods."""

    _constants_generator = cached_property(lambda self: _FakeConstantsGenerator())
    _output_file_extension = cached_property(lambda self: ".txt")
    _schemas_generator = cached_property(lambda self: _FakeSchemasGenerator())
    output_type = cached_property(lambda self: PtOutputType.TYPESCRIPT)


class TestBaseOutputWriterFactory:
    """Build a small concrete BaseOutputWriter fake for this module only."""

    @classmethod
    def yield_fixture_unpatched(cls) -> AbstractContextManager[_FakeBaseOutputWriter]:
        """Yield :class:`_FakeBaseOutputWriter` with stubbed generators."""
        return nullcontext(_FakeBaseOutputWriter())


def test_write_constants(tmp_path: Path) -> None:
    """write_constants should write only the constants file."""
    config = TestPtFileConfigFactory.build(file_name="base_writer_example")

    with TestBaseOutputWriterFactory.yield_fixture_unpatched() as writer:
        assert writer.write_constants(config, tmp_path, ()) is None

    constants_path = tmp_path / "typescript_constants_base_writer_example.txt"
    schemas_path = tmp_path / "typescript_schemas_base_writer_example.txt"
    assert constants_path.read_text(encoding="utf-8") == _FAKE_CONSTANTS_CONTENT
    assert not schemas_path.exists()


def test_write_schemas(tmp_path: Path) -> None:
    """write_schemas should write only the schemas file."""
    config = TestPtFileConfigFactory.build(file_name="base_writer_example")

    with TestBaseOutputWriterFactory.yield_fixture_unpatched() as writer:
        assert writer.write_schemas(config, tmp_path, ()) is None

    schemas_path = tmp_path / "typescript_schemas_base_writer_example.txt"
    constants_path = tmp_path / "typescript_constants_base_writer_example.txt"
    assert schemas_path.read_text(encoding="utf-8") == _FAKE_SCHEMAS_CONTENT
    assert not constants_path.exists()


@pytest.mark.parametrize(
    "abstract_property",
    [
        BaseOutputWriter.output_type,
        BaseOutputWriter._constants_generator,
        BaseOutputWriter._output_file_extension,
        BaseOutputWriter._schemas_generator,
    ],
)
def test_base_abstract_properties_raise_not_implemented(
    abstract_property: property,
) -> None:
    """BaseOutputWriter abstract properties should raise NotImplementedError."""
    assert abstract_property.fget is not None

    with (
        TestBaseOutputWriterFactory.yield_fixture_unpatched() as writer,
        pytest.raises(NotImplementedError),
    ):
        abstract_property.fget(writer)
