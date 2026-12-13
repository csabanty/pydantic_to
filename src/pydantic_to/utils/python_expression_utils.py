"""Format generated Python constructor expressions without external tools."""

from __future__ import annotations

import ast
import json
import tokenize
from io import StringIO


def _inline_python_expression(node: ast.AST) -> str:
    """Render an expression on one line with double-quoted string literals.

    Args:
        node: Parsed expression to render.

    Returns:
        Python expression with normalized spacing and string quotes.

    Examples:
        >>> node = ast.parse("pa.field('name', pa.string())", mode="eval").body
        >>> _inline_python_expression(node)
        'pa.field("name", pa.string())'

        >>> node = ast.parse("b'bytes'", mode="eval").body
        >>> _inline_python_expression(node)
        "b'bytes'"
    """
    # Replace string tokens rather than quote characters inside string values.
    # Keep Unicode characters intact; JSON surrogate pairs change Python strings.
    # Escape lone surrogates so generated source remains valid UTF-8.
    # Bytes and f-strings retain their Python representation.
    return tokenize.untokenize(
        token._replace(
            string=json.dumps(ast.literal_eval(token.string), ensure_ascii=False)
            .encode("utf-8", errors="backslashreplace")
            .decode("utf-8")
        )
        if token.type == tokenize.STRING
        and not token.string.lower().startswith(("f", "rf"))
        and isinstance(ast.literal_eval(token.string), str)
        else token
        for token in tokenize.generate_tokens(StringIO(ast.unparse(node)).readline)
    ).strip()


def format_python_expression(expression: str, prefix: str = "", indent: int = 0) -> str:
    """Format a Python expression for a generated module using an 88-character width.

    Short expressions stay on one line. Long calls, lists, and tuples expand with
    four-space indentation and trailing commas. Scalar literals stay intact even
    when they exceed the line width.

    Args:
        expression: Python expression to format, e.g. a PyArrow schema constructor.
        prefix: Text before the expression, e.g. an assignment or keyword argument.
        indent: Existing indentation width, included when measuring line lengths.
            The caller supplies the first line's indentation.

    Returns:
        Formatted expression, including the prefix and any continuation indentation.

    Examples:
        >>> format_python_expression("pa.field('name', pa.string())")
        'pa.field("name", pa.string())'

        >>> format_python_expression("pa.string()", prefix="NAME_TYPE = ")
        'NAME_TYPE = pa.string()'

        >>> expression = "pa.schema([pa.field('alpha', pa.string(), nullable=False), pa.field('beta', pa.int64(), nullable=False)])"
        >>> print(format_python_expression(expression, prefix="SCHEMA = "))
        SCHEMA = pa.schema(
            [
                pa.field("alpha", pa.string(), nullable=False),
                pa.field("beta", pa.int64(), nullable=False),
            ],
        )
    """
    node = ast.parse(expression, mode="eval").body
    return _format_python_expression_node(node, prefix, indent)


def _format_python_expression_node(
    node: ast.AST, prefix: str, indent: int, suffix_width: int = 0
) -> str:
    """Format one expression and recursively indent its arguments or elements.

    Args:
        node: Parsed expression to format.
        prefix: Text before this expression, e.g. ``nullable=``.
        indent: Width of this expression's existing indentation.
        suffix_width: Space to reserve for a following comma or other punctuation.

    Returns:
        Expression text with continuation lines indented relative to ``indent``.

    Examples:
        >>> node = ast.parse("False", mode="eval").body
        >>> _format_python_expression_node(node, "nullable=", 4, 1)
        'nullable=False'

        >>> node = ast.parse("pa.string()", mode="eval").body
        >>> _format_python_expression_node(node, "", 4)
        'pa.string()'
    """
    inline = _inline_python_expression(node)

    # Nested arguments need room for their trailing comma before deciding they fit.
    if indent + len(prefix) + len(inline) + suffix_width <= 88:
        return prefix + inline

    if isinstance(node, ast.Call):
        function = _inline_python_expression(node.func)

        # Positional arguments precede keywords; **kwargs has no keyword name.
        entries = [("", argument) for argument in node.args]
        entries.extend(
            ("**" if keyword.arg is None else f"{keyword.arg}=", keyword.value)
            for keyword in node.keywords
        )

        children = [
            " " * (indent + 4)
            + _format_python_expression_node(argument, argument_prefix, indent + 4, 1)
            + ","
            for argument_prefix, argument in entries
        ]

        formatted_children = "\n".join(children)
        closing_indent = " " * indent

        return f"{prefix}{function}(\n{formatted_children}\n{closing_indent})"

    if isinstance(node, (ast.List, ast.Tuple)):
        opening, closing = ("[", "]") if isinstance(node, ast.List) else ("(", ")")

        children = [
            " " * (indent + 4)
            + _format_python_expression_node(element, "", indent + 4, 1)
            + ","
            for element in node.elts
        ]

        formatted_children = "\n".join(children)
        closing_indent = " " * indent

        return f"{prefix}{opening}\n{formatted_children}\n{closing_indent}{closing}"

    return prefix + inline
