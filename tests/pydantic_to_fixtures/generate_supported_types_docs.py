"""Generate the supported-type documentation from the same expectations used by tests."""

from __future__ import annotations

import argparse
import re
import sys
from collections.abc import Sequence
from dataclasses import fields
from html import escape
from pathlib import Path
from textwrap import fill
from typing import Final

if sys.version_info >= (3, 15):
    from typing import TypeForm
else:
    from typing_extensions import TypeForm

from pydantic_to_fixtures.supported_type_case import SupportedTypeCase
from pydantic_to_fixtures.supported_type_cases import SUPPORTED_TYPE_CASES

_CLASSIFICATION_FIELDS: Final[tuple[str, ...]] = tuple(
    field.name
    for field in fields(SupportedTypeCase)
    if field.name.startswith("is_") and field.name != "is_optional"
)

_COLUMN_LABELS: Final[tuple[str, ...]] = (
    "Label",
    "Case",
    "Type Hint",
    "Unwrapped Type",
    "Matches",
)


def render_supported_types_documentation(
    cases: Sequence[SupportedTypeCase] = SUPPORTED_TYPE_CASES,
) -> str:
    """Render an HTML table suitable for Markdown documentation and static site builders.

    Expectations come from cases, never from running the predicates being documented.
    All labels and type representations are escaped before being inserted into HTML.
    """
    rows = []
    for case in sorted(
        cases, key=lambda case: (case.label.casefold(), case.field_name)
    ):
        matches = ", ".join(
            field.removeprefix("is_").replace("_", " ")
            for field in _CLASSIFICATION_FIELDS
            if getattr(case, field)
        )
        cells = (
            escape(case.label),
            f"<code>{escape(case.field_name)}</code>",
            f"<code>{escape(_documentation_type_label(case.python_type) if case.type_name is None else case.type_name)}</code>",
            f"<code>{escape(_documentation_type_label(case.unwrapped_type) if case.unwrapped_type_name is None else case.unwrapped_type_name)}</code>",
            escape(matches) if matches else "None",
        )
        rows.append(
            "<tr>\n"
            + "\n".join(
                fill(
                    f"<td>{cell}</td>",
                    width=120,
                    break_long_words=False,
                    break_on_hyphens=False,
                )
                for cell in cells
            )
            + "\n</tr>"
        )

    return (
        "# Supported Types\n\n"
        "<!-- Generated from supported type cases. Regenerate instead of editing rows. -->\n\n"
        "These [supported cases](https://github.com/csabanty/pydantic_to/blob/main/tests/pydantic_to_fixtures/supported_type_cases.py) "
        "are covered by tests, with their expected classifications shown below.\n\n"
        "<!-- markdownlint-disable MD033 -->\n"
        "<!-- Disable to use HTML. -->\n\n"
        '<div class="supported-types-table" role="region" aria-label="Supported Types" tabindex="0">\n'
        "<table>\n"
        "<thead>\n<tr>\n"
        + _supported_types_column_headers()
        + "\n"
        + "</tr>\n</thead>\n<tbody>\n"
        + "\n".join(rows)
        + "\n</tbody>\n</table>\n</div>\n\n<!-- markdownlint-enable MD033 -->\n"
    )


def write_supported_types_documentation(
    output_path: Path, *, readme_path: Path | None = None
) -> None:
    """Write a generated supported-types page, creating its parent directory if needed."""
    if readme_path is not None:
        _update_supported_types_readme(readme_path)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(render_supported_types_documentation(), encoding="utf-8")


def _documentation_type_label(type_hint: TypeForm[object]) -> str:
    """Use readable type names while retaining generic arguments and annotation metadata."""
    if isinstance(type_hint, type):
        library_name = type_hint.__module__.split(".", maxsplit=1)[0]
        if library_name in {"builtins", "pydantic_to_fixtures"}:
            return type_hint.__qualname__

        return f"{library_name}.{type_hint.__qualname__}"

    label = repr(type_hint)
    label = re.sub(r"pydantic_to_fixtures\.[a-z_]+\.", "", label)
    return re.sub(r"<class '([^']+)'>", r"\1", label)


def _generate_supported_types_docs_cli() -> None:
    """Accept an explicit destination so the same command works in any checkout."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--readme", type=Path)
    args = parser.parse_args()
    write_supported_types_documentation(args.output, readme_path=args.readme)


def _supported_types_column_headers() -> str:
    """Render accessible column headings without hover-only descriptions."""
    return "\n".join(
        f'<th scope="col">{escape(label)}</th>' for label in _COLUMN_LABELS
    )


def _update_supported_types_readme(readme_path: Path) -> None:
    """Keep the linked README count synchronized with the registered supported annotations."""
    readme, count = re.subn(
        r"(?m)^\[~\d+ base types\]\(https://github\.com/csabanty/pydantic_to/blob/main/docs/supported_types\.md\) are tested and supported\.$",
        (
            f"[~{len(SUPPORTED_TYPE_CASES)} base types]"
            "(https://github.com/csabanty/pydantic_to/blob/main/docs/supported_types.md) "
            "are tested and supported."
        ),
        readme_path.read_text(encoding="utf-8"),
    )
    if count != 1:
        raise ValueError(
            "Expected exactly one linked Supported Types count in the README."
        )

    readme_path.write_text(readme, encoding="utf-8")


if __name__ == "__main__":
    _generate_supported_types_docs_cli()
