"""Tests for configurable generated output style."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from pydantic_to_fixtures.pydantic_to_fixture_factories import TestPtStyleConfigFactory


@pytest.mark.parametrize("json_indent", (0, 1, 2, 4))
def test_pt_style_config_json_indent(json_indent: int) -> None:
    """Support compact multiline JSON and conventional positive indentation widths."""
    config = TestPtStyleConfigFactory.build_minimal(json_indent=json_indent)

    assert config.json_indent == json_indent


def test_pt_style_config_rejects_negative_json_indent() -> None:
    """Reject indentation below the minimum supported width."""
    with pytest.raises(ValidationError, match="greater than or equal to 0"):
        TestPtStyleConfigFactory.build_minimal(json_indent=-1)
