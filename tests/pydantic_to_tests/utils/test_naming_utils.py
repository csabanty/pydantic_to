"""Tests for pydantic_to.utils.naming_utils."""

from __future__ import annotations

import pytest

from pydantic_to.utils.naming_utils import (
    camel_to_screaming_snake,
    format_model_full_path,
    format_python_model_name,
)
from pydantic_to_fixtures.fixture_pt_types import PtExampleModel
from pydantic_to_fixtures.fixture_types import SupportedGenericModel


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("User", "USER"),
        ("UserProfile", "USER_PROFILE"),
        ("HTTPResponse", "HTTP_RESPONSE"),
        ("UserID", "USER_ID"),
        ("Address2Line", "ADDRESS2_LINE"),
        ("AllTypesDemoTypedDict", "ALL_TYPES_DEMO_TYPED_DICT"),
    ],
)
def test_camel_to_screaming_snake(name: str, expected: str) -> None:
    """Convert CapWords names including acronyms and digits into SCREAMING_SNAKE_CASE."""
    assert camel_to_screaming_snake(name) == expected


def test_format_model_full_path() -> None:
    """Return dotted module and qualified class name for a model class."""
    assert (
        format_model_full_path(PtExampleModel)
        == "pydantic_to_fixtures.fixture_pt_types.PtExampleModel"
    )


def test_format_model_full_path_without_module() -> None:
    """Fall back to __qualname__ when a dynamic type has an empty __module__."""
    anonymous_model = type("AnonymousModel", (), {"__module__": ""})
    assert format_model_full_path(anonymous_model) == "AnonymousModel"


@pytest.mark.parametrize(
    ("model", "expected"),
    (
        (PtExampleModel, "PtExampleModel"),
        (SupportedGenericModel, "SupportedGenericModel"),
        (SupportedGenericModel[str], "SupportedGenericModel_str"),
        (SupportedGenericModel[tuple[int, str]], "SupportedGenericModel_tuple_int_str"),
        (
            SupportedGenericModel[list[dict[str, int]]],
            "SupportedGenericModel_list_dict_str_int",
        ),
    ),
)
def test_format_python_model_name(model: type[object], expected: str) -> None:
    """Preserve ordinary model names and flatten specialized generic punctuation."""
    formatted = format_python_model_name(model)

    assert formatted == expected
    assert formatted.isidentifier()


def test_format_python_model_name_preserves_valid_identifier() -> None:
    """Keep valid identifiers unchanged, including their existing underscores."""
    model = type("_User_Name_", (), {})

    assert format_python_model_name(model) == "_User_Name_"
