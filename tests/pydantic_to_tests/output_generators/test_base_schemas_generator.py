"""Tests for pydantic_to.output_generators.base_schemas_generator.BaseSchemasGenerator."""

from __future__ import annotations

from collections.abc import Sequence
from contextlib import AbstractContextManager, nullcontext

from pydantic_to.dtos.internal_dtos import PtTraversedField
from pydantic_to.dtos.pt_config import PydanticToFileConfig
from pydantic_to.output_generators.base_schemas_generator import BaseSchemasGenerator
from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    TestPydanticToFileConfigFactory,
)

_FAKE_SCHEMAS_CONTENT = "FAKE_SCHEMAS_CONTENT"


class _FakeBaseSchemasGenerator(BaseSchemasGenerator):
    """Thin BaseSchemasGenerator subclass for stub coverage."""

    def generate_schemas_content(
        self,
        config: PydanticToFileConfig,
        traversed_fields: Sequence[PtTraversedField],
    ) -> str:
        """Return fixed schemas content."""
        return _FAKE_SCHEMAS_CONTENT


class TestBaseSchemasGeneratorFactory:
    """Build a small concrete BaseSchemasGenerator fake for this module only."""

    @classmethod
    def yield_fixture_unpatched(
        cls,
    ) -> AbstractContextManager[_FakeBaseSchemasGenerator]:
        """Yield :class:`_FakeBaseSchemasGenerator`."""
        return nullcontext(_FakeBaseSchemasGenerator())


def test_generate_schemas_content() -> None:
    """generate_schemas_content should return the subclass stub content."""
    config = TestPydanticToFileConfigFactory.build()

    with TestBaseSchemasGeneratorFactory.yield_fixture_unpatched() as generator:
        assert generator.generate_schemas_content(config, ()) == _FAKE_SCHEMAS_CONTENT
