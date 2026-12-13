"""Tests for pydantic_to.output_generators.base_constants_generator.BaseConstantsGenerator."""

from __future__ import annotations

from collections.abc import Sequence
from contextlib import AbstractContextManager, nullcontext

import pytest

from pydantic_to.dtos.internal_dtos import PtTraversedField
from pydantic_to.output_generators.base_constants_generator import (
    BaseConstantsGenerator,
)
from pydantic_to.pt_config.pt_config import PtFileConfig
from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    TestPtFileConfigFactory,
)

_FAKE_CONSTANTS_CONTENT = "FAKE_CONSTANTS_CONTENT"


class _FakeBaseConstantsGenerator(BaseConstantsGenerator):
    """Thin BaseConstantsGenerator subclass for stub coverage."""

    def generate_constants_content(
        self,
        config: PtFileConfig,
        traversed_fields: Sequence[PtTraversedField],
    ) -> str:
        """Return fixed constants content."""
        return _FAKE_CONSTANTS_CONTENT


class TestBaseConstantsGeneratorFactory:
    """Build a small concrete BaseConstantsGenerator fake for this module only."""

    @classmethod
    def yield_fixture_unpatched(
        cls,
    ) -> AbstractContextManager[_FakeBaseConstantsGenerator]:
        """Yield :class:`_FakeBaseConstantsGenerator`."""
        return nullcontext(_FakeBaseConstantsGenerator())


def test_generate_constants_content() -> None:
    """generate_constants_content should return the subclass stub content."""
    config = TestPtFileConfigFactory.build()

    with TestBaseConstantsGeneratorFactory.yield_fixture_unpatched() as generator:
        assert generator.generate_constants_content(config, ()) == (
            _FAKE_CONSTANTS_CONTENT
        )


def test_generate_constants_content_base_raises_not_implemented() -> None:
    """BaseConstantsGenerator.generate_constants_content should raise NotImplementedError."""
    config = TestPtFileConfigFactory.build()

    with (
        TestBaseConstantsGeneratorFactory.yield_fixture_unpatched() as generator,
        pytest.raises(NotImplementedError),
    ):
        BaseConstantsGenerator.generate_constants_content(generator, config, ())
