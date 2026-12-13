"""Tests for formatting executable Python constructor expressions."""

from __future__ import annotations

import ast

import pytest

from pydantic_to.utils.python_expression_utils import format_python_expression


@pytest.mark.parametrize(
    ("expression", "expected"),
    (
        ("pa.string()", "pa.string()"),
        ("pa.field('name', pa.string())", 'pa.field("name", pa.string())'),
        ("pa.timestamp('us', tz='UTC')", 'pa.timestamp("us", tz="UTC")'),
        ("b'bytes'", "b'bytes'"),
        ("'a' * 100", '"a" * 100'),
    ),
)
def test_format_python_expression_inline(expression: str, expected: str) -> None:
    """Preserve short expressions and normalize only string literal quoting."""
    assert format_python_expression(expression) == expected


def test_format_python_expression_nested_calls() -> None:
    """Expand long calls with valid indentation and trailing commas."""
    expression = "pa.schema([pa.field('alpha', pa.string(), nullable=False), pa.field('beta', pa.int64(), nullable=False)])"
    assert format_python_expression(expression, prefix="SCHEMA = ") == (
        "SCHEMA = pa.schema(\n"
        "    [\n"
        '        pa.field("alpha", pa.string(), nullable=False),\n'
        '        pa.field("beta", pa.int64(), nullable=False),\n'
        "    ],\n"
        ")"
    )


def test_format_python_expression_long_literals() -> None:
    """Keep long scalar literals intact when they cannot be split into calls."""
    expression = repr("x" * 100)
    formatted = format_python_expression(expression)
    assert ast.literal_eval(formatted) == "x" * 100


def test_format_python_expression_tuple() -> None:
    """Preserve tuple values in custom constructor expressions."""
    expression = repr(tuple(str(index) * 30 for index in range(4)))
    formatted = format_python_expression(expression)
    assert formatted.startswith("(\n")
    assert ast.literal_eval(formatted) == tuple(str(index) * 30 for index in range(4))


def test_format_python_expression_keyword_unpacking() -> None:
    """Preserve keyword unpacking in long custom constructor expressions."""
    expression = "pa.field('" + "x" * 70 + "', pa.string(), **field_options)"
    formatted = format_python_expression(expression)
    assert "\n    **field_options,\n" in formatted
    assert ast.dump(ast.parse(formatted)) == ast.dump(ast.parse(expression))


def test_format_python_expression_nested_trailing_comma_width() -> None:
    """Include trailing commas when deciding whether nested calls fit a line."""
    expression = (
        "pa.schema((pa.field('value', pa.map_(pa.string(), "
        "cast('Any', pa.field('value', pa.list_(pa.field('item', pa.int64(), "
        "nullable=False)), nullable=False))), nullable=False),))"
    )
    formatted = format_python_expression(expression, prefix="SCHEMA = ")
    assert all(len(line) <= 88 for line in formatted.splitlines())
    assert ast.dump(ast.parse(formatted)) == ast.dump(
        ast.parse("SCHEMA = " + expression)
    )


@pytest.mark.parametrize(
    ("expression", "expected"),
    (
        ("[]", "[]"),
        ("()", "()"),
        ("('only',)", '("only",)'),
        ("['one', ('two',)]", '["one", ("two",)]'),
        ("{'name': 'value'}", '{"name": "value"}'),
        ("{'one', 'two'}", '{"one", "two"}'),
        ("factory( *items, **options )", "factory(*items, **options)"),
        (
            "factory('one', option='two', **options)",
            'factory("one", option="two", **options)',
        ),
        ("factory(item for item in values)", "factory((item for item in values))"),
        ("[str(item) for item in values]", "[str(item) for item in values]"),
        ("None", "None"),
        ("True", "True"),
        ("False", "False"),
        ("...", "..."),
        ("-123", "-123"),
        ("1_000", "1000"),
        ("1.25", "1.25"),
        ("1 + 2j", "1 + 2j"),
        ("b'\\x00\\xff'", "b'\\x00\\xff'"),
        ("r'path\\to\\file'", '"path\\\\to\\\\file"'),
        ("'say \"hello\"'", '"say \\"hello\\""'),
        ('"it\'s fine"', '"it\'s fine"'),
        ("'line\\nnext\\tcolumn\\rreturn'", '"line\\nnext\\tcolumn\\rreturn"'),
        ("'\\x00\\b\\f'", '"\\u0000\\b\\f"'),
        ("'first' 'second'", '"firstsecond"'),
        ("'é漢字'", '"é漢字"'),
        ("'😀'", '"😀"'),
        ("'\\ud800'", '"\\ud800"'),
        ("f'name={name}'", "f'name={name}'"),
    ),
)
def test_format_python_expression_literals_and_arguments(
    expression: str, expected: str
) -> None:
    """Keep literal values and argument forms intact while normalizing quotes."""
    formatted = format_python_expression(expression)

    assert formatted == expected
    assert ast.dump(ast.parse(formatted)) == ast.dump(ast.parse(expression))


@pytest.mark.parametrize("indent", (0, 4, 12))
@pytest.mark.parametrize("prefix", ("", "SCHEMA = ", "field="))
@pytest.mark.parametrize("width", (87, 88, 89))
def test_format_python_expression_line_width_boundary(
    indent: int, prefix: str, width: int
) -> None:
    """Count the prefix and existing indentation at the inclusive width limit."""
    value = "x" * (width - indent - len(prefix) - len('factory("")'))
    expression = f"factory({value!r})"

    if width <= 88:
        expected = f'{prefix}factory("{value}")'
    else:
        expected = (
            f"{prefix}factory(\n"
            + " " * (indent + 4)
            + f'"{value}",\n'
            + " " * indent
            + ")"
        )

    assert (
        format_python_expression(expression, prefix=prefix, indent=indent) == expected
    )


@pytest.mark.parametrize(
    ("expression", "expected"),
    (
        (
            "factory(first_option=one, second_option=two, third_option=three, fourth_option=four, **options)",
            (
                "factory(\n"
                "    first_option=one,\n"
                "    second_option=two,\n"
                "    third_option=three,\n"
                "    fourth_option=four,\n"
                "    **options,\n"
                ")"
            ),
        ),
        (
            "factory('first', *items, first_option=one, second_option=two, third_option=three, **options)",
            (
                "factory(\n"
                '    "first",\n'
                "    *items,\n"
                "    first_option=one,\n"
                "    second_option=two,\n"
                "    third_option=three,\n"
                "    **options,\n"
                ")"
            ),
        ),
        (
            "['first element with a long value', 'second element with a long value', ('nested', 'tuple')]",
            (
                "[\n"
                '    "first element with a long value",\n'
                '    "second element with a long value",\n'
                '    ("nested", "tuple"),\n'
                "]"
            ),
        ),
        (
            "('first element with a long value', 'second element with a long value', ['nested', 'list'])",
            (
                "(\n"
                '    "first element with a long value",\n'
                '    "second element with a long value",\n'
                '    ["nested", "list"],\n'
                ")"
            ),
        ),
    ),
)
def test_format_python_expression_expanded_arguments(
    expression: str, expected: str
) -> None:
    """Expand lists, tuples, positional arguments, and keyword arguments."""
    formatted = format_python_expression(expression)

    assert formatted == expected
    assert ast.dump(ast.parse(formatted)) == ast.dump(ast.parse(expression))
    assert format_python_expression(formatted) == formatted


@pytest.mark.parametrize(
    "expression",
    (
        "",
        "   ",
        "factory(",
        "['missing bracket'",
        "value = 1",
        "one; two",
        "factory(option=)",
        "factory(option=one, two)",
        "'unterminated",
        "return None",
    ),
)
def test_format_python_expression_invalid_syntax(expression: str) -> None:
    """Report invalid expressions instead of emitting malformed Python source."""
    with pytest.raises(SyntaxError):
        format_python_expression(expression)


@pytest.mark.parametrize(
    "expression",
    (
        "factory([inner('first', nullable=True), inner('second', nullable=False)], metadata={'name': 'schema'}, **options)",
        "factory((value for value in values if value is not None), metadata={'description': 'long enough to expand'})",
        "factory(*['first element with a long value', 'second element with a long value'], **{'option': 'value'})",
        "{'first element with a long value': 'second element with a long value', 'third element': 'fourth element'}",
        "['😀', 'é', '\\udfff', b'\\x00\\xff', 'embedded\\nnewline', 'quote\\\"backslash\\\\']",
        "f'prefix {value!r:>12} suffix'",
        "'long unsplittable scalar value that must preserve its entire value even after exceeding the configured line width by several characters'",
    ),
)
def test_format_python_expression_preserves_syntax_tree(expression: str) -> None:
    """Keep custom expressions equivalent and stable through repeated formatting."""
    formatted = format_python_expression(expression)

    assert ast.dump(ast.parse(formatted)) == ast.dump(ast.parse(expression))
    assert format_python_expression(formatted) == formatted
