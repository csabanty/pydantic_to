"""Tests for PtJinja."""

from __future__ import annotations

from pydantic_to_fixtures.pydantic_to_fixture_factories import TestPtJinjaFactory


def test_render() -> None:
    """Render should fill a constants_elastic template from context."""
    with TestPtJinjaFactory.yield_fixture_unpatched() as jinja:
        content = jinja.render(
            "constants_elastic.py.j2",
            file_name="example",
            constants_class_name="EXAMPLE_CONSTANTS",
            constants=(
                {"name": "VALUE", "value": "value", "wrapped": False},
                {"name": "NESTED__FLAG", "value": "nested.flag", "wrapped": False},
            ),
        )

    assert content == (
        '"""Auto-generated constants for example."""\n'
        "\n"
        "from __future__ import annotations\n"
        "\n"
        "\n"
        "class EXAMPLE_CONSTANTS:\n"
        '    """Constants for example to avoid hard-coding strings in client code."""\n'
        "\n"
        '    VALUE = "value"\n'
        '    NESTED__FLAG = "nested.flag"\n'
    )


def test_render_wrapped_constant() -> None:
    """Render should emit multi-line assignments when wrapped is True."""
    with TestPtJinjaFactory.yield_fixture_unpatched() as jinja:
        content = jinja.render(
            "constants_elastic.py.j2",
            file_name="example",
            constants_class_name="EXAMPLE_CONSTANTS",
            constants=(
                {
                    "name": "LONG_PATH",
                    "value": "a" * 80,
                    "wrapped": True,
                },
            ),
        )

    assert '    LONG_PATH = (\n        "' + ("a" * 80) + '"\n    )\n' in content
