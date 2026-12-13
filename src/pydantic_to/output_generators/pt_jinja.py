"""Shared Jinja2 environment for pydantic_to output templates."""

from __future__ import annotations

from datetime import datetime, timezone
from functools import cached_property
from pathlib import Path

from jinja2 import Environment, FileSystemLoader


class PtJinja:
    """Jinja2 loader rooted at output_templates."""

    _TEMPLATES_DIR = Path(__file__).parent.parent / "output_templates"

    _env = cached_property(
        lambda self: Environment(  # nosec B701 - no XSS risk since autoescape is off for templates emitting Python/TypeScript source, not HTML
            loader=FileSystemLoader(str(self._TEMPLATES_DIR)),
            autoescape=False,
            keep_trailing_newline=True,
            lstrip_blocks=True,
            trim_blocks=True,
        )
    )

    def get_generated_at_timestamp(self) -> str:
        """Return the current UTC timestamp formatted for generated file headers.

        Returns:
            UTC ISO-8601 timestamp string with microsecond precision.

        Examples:
            >>> PtJinja().get_generated_at_timestamp()  # doctest: +ELLIPSIS
            '...+00:00'
        """
        return datetime.now(timezone.utc).isoformat(sep=" ", timespec="microseconds")

    def render(self, template_name: str, **context: object) -> str:
        """Render a Jinja2 template from output_templates.

        Args:
            template_name: Template filename under output_templates, e.g. 'schemas_typescript.ts.j2'.
            **context: Template variables passed to Jinja2 render.

        Returns:
            Rendered template output.

        Raises:
            jinja2.TemplateNotFound: If template_name does not exist in output_templates.
        """
        return self._env.get_template(template_name).render(**context)
