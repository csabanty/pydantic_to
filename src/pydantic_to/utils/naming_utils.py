"""Naming helpers for pydantic_to generated identifiers."""

from __future__ import annotations

import re
from typing import Final

# Splits consecutive uppercase acronyms from the next capitalized word, e.g. HTTPResponse -> HTTP_Response.
_CAMEL_TO_SNAKE_ACRONYM_BOUNDARY: Final[re.Pattern[str]] = re.compile(
    r"([A-Z]+)([A-Z][a-z])"
)

# Splits a lowercase letter or digit from a following uppercase letter, e.g. UserProfile -> User_Profile, Address2Line -> Address2_Line.
_CAMEL_TO_SNAKE_WORD_BOUNDARY: Final[re.Pattern[str]] = re.compile(r"([a-z0-9])([A-Z])")


def camel_to_screaming_snake(name: str) -> str:
    """Convert a CapWords model or enum name into SCREAMING_SNAKE_CASE.

    Args:
        name: CapWords identifier to convert, e.g. 'UserProfile'.

    Returns:
        Converted SCREAMING_SNAKE_CASE identifier.

    Examples:
        >>> camel_to_screaming_snake("UserProfile")
        'USER_PROFILE'

        >>> camel_to_screaming_snake("HTTPResponse")
        'HTTP_RESPONSE'

        >>> camel_to_screaming_snake("Address2Line")
        'ADDRESS2_LINE'
    """
    with_acronym_splits = _CAMEL_TO_SNAKE_ACRONYM_BOUNDARY.sub(r"\1_\2", name)
    with_word_splits = _CAMEL_TO_SNAKE_WORD_BOUNDARY.sub(r"\1_\2", with_acronym_splits)
    return with_word_splits.upper()


def format_model_full_path(model: type[object]) -> str:
    """Return the dotted module and qualified class name for model.

    Args:
        model: Class to format, e.g. a Pydantic model, dataclass, TypedDict, or Enum.

    Returns:
        Dotted module and qualname string, or qualname alone when __module__ is empty.

    Examples:
        >>> from pydantic import BaseModel
        >>> format_model_full_path(BaseModel)
        'pydantic.main.BaseModel'
    """
    if model.__module__:
        return f"{model.__module__}.{model.__qualname__}"

    return model.__qualname__


def format_python_model_name(model: type[object]) -> str:
    """Return a Python identifier for a model, including specialized generic models.

    Args:
        model: Class whose name is used in a generated Python identifier.

    Returns:
        The class name, with punctuation in generic specializations replaced by underscores.

    Examples:
        User -> 'User'
        Page[str] -> 'Page_str'
        Page[tuple[int, str]] -> 'Page_tuple_int_str'
    """
    name = model.__name__
    if name.isidentifier():
        return name

    return re.sub(r"\W+", "_", name).strip("_")
