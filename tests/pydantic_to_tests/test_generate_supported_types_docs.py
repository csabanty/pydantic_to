"""Tests for the supported-type documentation generator."""

from __future__ import annotations

import re
from dataclasses import replace
from pathlib import Path
from typing import Any
from xml.etree.ElementTree import fromstring

import pytest

from pydantic_to_fixtures import SUPPORTED_TYPE_CASES, SupportedTypeCase
from pydantic_to_fixtures.generate_supported_types_docs import (
    render_supported_types_documentation,
    write_supported_types_documentation,
)


def test_render_supported_types_documentation_column_headers() -> None:
    """Column headings should retain their labels and scope without tooltips."""
    page = render_supported_types_documentation(())
    table = fromstring(
        "<table>" + page.split("<table>", 1)[1].split("</table>", 1)[0] + "</table>"
    )

    assert [
        (header.text, header.attrib) for header in table.findall("thead/tr/th")
    ] == [
        ("Label", {"scope": "col"}),
        ("Case", {"scope": "col"}),
        ("Type Hint", {"scope": "col"}),
        ("Unwrapped Type", {"scope": "col"}),
        ("Matches", {"scope": "col"}),
    ]


def test_render_supported_types_documentation_empty_cases() -> None:
    """An empty catalog should still produce a complete accessible table."""
    page = render_supported_types_documentation(())

    assert page.split("<!-- markdownlint-disable MD033 -->", 1)[0] == (
        "# Supported Types\n\n"
        "<!-- Generated from supported type cases. Regenerate instead of editing rows. -->\n\n"
        "These [supported cases](https://github.com/csabanty/pydantic_to/blob/main/tests/pydantic_to_fixtures/supported_type_cases.py) "
        "are covered by tests, with their expected classifications shown below.\n\n"
    )
    assert "<caption>" not in page
    assert (
        page.split("<tbody>\n", 1)[1]
        == "\n</tbody>\n</table>\n</div>\n\n<!-- markdownlint-enable MD033 -->\n"
    )


def test_render_supported_types_documentation_escapes_html() -> None:
    """Labels and type representations must remain text rather than become executable HTML."""
    invalid_type_hint: Any = "<type & hint>"
    invalid_unwrapped_type: Any = "<unwrapped>"
    case = replace(
        SUPPORTED_TYPE_CASES[0],
        field_name="<case>",
        label='<script>alert("label")</script>',
        python_type=invalid_type_hint,
        type_name=None,
        unwrapped_type=invalid_unwrapped_type,
    )
    page = render_supported_types_documentation((case,))
    row = page.split("<tbody>\n", 1)[1].split("\n</tbody>", 1)[0]

    assert "".join(row.splitlines()) == (
        "<tr><td>&lt;script&gt;alert(&quot;label&quot;)&lt;/script&gt;</td>"
        "<td><code>&lt;case&gt;</code></td>"
        "<td><code>&#x27;&lt;type &amp; hint&gt;&#x27;</code></td>"
        "<td><code>&#x27;&lt;unwrapped&gt;&#x27;</code></td>"
        "<td>url</td></tr>"
    )


def test_render_supported_types_documentation_excludes_fixture_names() -> None:
    """Public documentation should describe supported concepts without test fixture names."""
    page = render_supported_types_documentation()

    table = page.split("<table>\n", 1)[1]
    assert re.findall(r"Supported[A-Z]\w*|pydantic_to_fixtures", table) == []
    assert page.count("<td><code>pydantic.BaseModel</code></td>") == 4
    assert page.count("<td><code>dataclasses.dataclass</code></td>") == 2


def test_render_supported_types_documentation_expected_classifications() -> None:
    """The table should display explicit classification expectations."""
    cases_by_name = {case.field_name: case for case in SUPPORTED_TYPE_CASES}
    page = render_supported_types_documentation(
        tuple(
            cases_by_name[name]
            for name in ("bool_value", "custom_class", "optional_int", "typed_dict")
        )
    )
    rows = page.split("<tbody>\n", 1)[1].split("\n</tbody>", 1)[0]

    rendered_rows = [
        "".join(row.splitlines()) + "</tr>"
        for row in rows.removesuffix("</tr>").split("</tr>\n")
    ]

    assert rendered_rows == [
        (
            "<tr><td>Bool</td><td><code>bool_value</code></td><td><code>bool</code></td>"
            "<td><code>bool</code></td><td>bool</td></tr>"
        ),
        (
            "<tr><td>Custom Class</td><td><code>custom_class</code></td>"
            "<td><code>class</code></td><td><code>class</code></td>"
            "<td>None</td></tr>"
        ),
        (
            "<tr><td>Optional Int</td><td><code>optional_int</code></td>"
            "<td><code>typing.Optional[int]</code></td><td><code>int</code></td>"
            "<td>int, numeric</td></tr>"
        ),
        (
            "<tr><td>Typed Dict</td><td><code>typed_dict</code></td>"
            "<td><code>typing.TypedDict</code></td><td><code>typing.TypedDict</code></td>"
            "<td>typed dict, typing slop model</td></tr>"
        ),
    ]


def test_render_supported_types_documentation_generic_type_name() -> None:
    """Display names should support any library and escape its markup."""
    case = replace(
        SUPPORTED_TYPE_CASES[0],
        type_name="other_library.Number<&>",
    )
    page = render_supported_types_documentation((case,))

    assert "<td><code>other_library.Number&lt;&amp;&gt;</code></td>" in page


@pytest.mark.parametrize(
    "case", SUPPORTED_TYPE_CASES, ids=[case.field_name for case in SUPPORTED_TYPE_CASES]
)
def test_render_supported_types_documentation_includes_case(
    case: SupportedTypeCase,
) -> None:
    """Each registered type should have exactly one labeled row in the generated table."""
    page = render_supported_types_documentation((case,))

    assert page.count("<tbody>\n<tr>") == 1
    assert page.count("</tr>\n</tbody>") == 1
    assert f"<td>{case.label}</td>\n<td><code>{case.field_name}</code></td>" in page


def test_render_supported_types_documentation_pydantic_names() -> None:
    """Pydantic aliases and classes should be visibly distinct from standard Python types."""
    cases_by_name = {case.field_name: case for case in SUPPORTED_TYPE_CASES}
    page = render_supported_types_documentation(
        tuple(cases_by_name[name] for name in ("positive_int", "http_url", "int_value"))
    )
    cells = [line for line in page.splitlines() if line.startswith("<td>")]

    assert cells == [
        "<td>Int</td>",
        "<td><code>int_value</code></td>",
        "<td><code>int</code></td>",
        "<td><code>int</code></td>",
        "<td>int, numeric</td>",
        "<td>Pydantic HTTP URL</td>",
        "<td><code>http_url</code></td>",
        "<td><code>pydantic.HttpUrl</code></td>",
        "<td><code>pydantic.HttpUrl</code></td>",
        "<td>url</td>",
        "<td>Pydantic Positive Int</td>",
        "<td><code>positive_int</code></td>",
        "<td><code>pydantic.PositiveInt</code></td>",
        "<td><code>int</code></td>",
        "<td>int, numeric</td>",
    ]


def test_render_supported_types_documentation_sorts_labels() -> None:
    """Rows should be alphabetical by display label even when the input is not sorted."""
    cases_by_name = {case.field_name: case for case in SUPPORTED_TYPE_CASES}
    cases = tuple(
        cases_by_name[name] for name in ("str_value", "bool_value", "int_value")
    )
    page = render_supported_types_documentation(cases)

    assert [
        line
        for line in page.splitlines()
        if line in {f"<td>{case.label}</td>" for case in cases}
    ] == [
        "<td>Bool</td>",
        "<td>Int</td>",
        "<td>Str</td>",
    ]


def test_write_supported_types_documentation(tmp_path: Path) -> None:
    """Writing should create missing directories and replace stale generated content."""
    output_path = tmp_path / "docs" / "supported_types.md"
    assert write_supported_types_documentation(output_path) is None
    assert (
        output_path.read_text(encoding="utf-8")
        == render_supported_types_documentation()
    )

    output_path.write_text("stale", encoding="utf-8")
    assert write_supported_types_documentation(output_path) is None
    assert (
        output_path.read_text(encoding="utf-8")
        == render_supported_types_documentation()
    )


_README_SUPPORTED_TYPES_LINE = (
    "[~{count} base types](https://github.com/csabanty/pydantic_to/blob/main/docs/supported_types.md) "
    "are tested and supported."
)


@pytest.mark.parametrize(
    "bullets",
    ("", f"{_README_SUPPORTED_TYPES_LINE.format(count=1)}\n" * 2),
)
def test_write_supported_types_documentation_invalid_readme(
    tmp_path: Path, bullets: str
) -> None:
    """A missing or ambiguous count should fail visibly without overwriting documentation."""
    readme_path = tmp_path / "README.md"
    readme_path.write_text(bullets, encoding="utf-8")
    output_path = tmp_path / "supported_types.md"

    with pytest.raises(
        ValueError,
        match=re.escape(
            "Expected exactly one linked Supported Types count in the README."
        ),
    ):
        write_supported_types_documentation(output_path, readme_path=readme_path)

    assert output_path.exists() is False
    assert readme_path.read_text(encoding="utf-8") == bullets


def test_write_supported_types_documentation_updates_readme_count(
    tmp_path: Path,
) -> None:
    """Regeneration should keep the linked supported-types count current."""
    readme_path = tmp_path / "README.md"
    readme_path.write_text(
        f"# pydantic_to\n\n{_README_SUPPORTED_TYPES_LINE.format(count=1)}\n",
        encoding="utf-8",
    )

    assert (
        write_supported_types_documentation(
            tmp_path / "docs" / "supported_types.md", readme_path=readme_path
        )
        is None
    )
    assert readme_path.read_text(encoding="utf-8") == (
        f"# pydantic_to\n\n{_README_SUPPORTED_TYPES_LINE.format(count=len(SUPPORTED_TYPE_CASES))}\n"
    )
