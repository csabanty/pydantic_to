"""Shared Jinja2 environment for pydantic_to output templates."""

from __future__ import annotations

from functools import cached_property
from pathlib import Path

from jinja2 import Environment, FileSystemLoader


class PtJinja:
    """Jinja2 loader rooted at output_templates."""

    _TEMPLATES_DIR = Path(__file__).parent.parent / "output_templates"

    # autoescape off: templates emit Python/TypeScript source, not HTML.
    _env = cached_property(
        lambda self: Environment(  # nosec B701
            loader=FileSystemLoader(str(self._TEMPLATES_DIR)),
            autoescape=False,
            keep_trailing_newline=True,
            lstrip_blocks=True,
            trim_blocks=True,
        )
    )

    def render(self, template_name: str, **context: object) -> str:
        """Render a template from output_templates."""
        return self._env.get_template(template_name).render(**context)
