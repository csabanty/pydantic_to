"""Tests for immutable PyArrow generation defaults."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    TestPtPyArrowConfigFactory,
)


def test_default_pyarrow_config() -> None:
    """Expose explicit Python expressions and inferred structured/collection defaults."""
    config = TestPtPyArrowConfigFactory.build_minimal()
    assert config.model_dump() == {
        "default_any_type": "pa.null()",
        "default_bool_type": "pa.bool_()",
        "default_bytes_type": "pa.binary()",
        "default_callable_type": "pa.null()",
        "default_complex_type": "pa.string()",
        "default_custom_object_type": "pa.null()",
        "default_date_type": "pa.date32()",
        "default_datetime_type": "pa.timestamp('us')",
        "default_decimal_type": "pa.string()",
        "default_dict_type": None,
        "default_float_type": "pa.float64()",
        "default_fraction_type": "pa.string()",
        "default_int_type": "pa.int64()",
        "default_ip_range_type": "pa.string()",
        "default_ip_type": "pa.string()",
        "default_none_type": "pa.null()",
        "default_pt_model_type": None,
        "default_string_secret_type": "pa.string()",
        "default_string_type": "pa.string()",
        "default_url_type": "pa.string()",
        "default_time_type": "pa.time64('us')",
        "default_timedelta_type": "pa.duration('us')",
        "default_pt_model_collection_type": "list",
    }


@pytest.mark.parametrize(
    "field_name",
    (
        "any",
        "bool",
        "bytes",
        "callable",
        "complex",
        "custom_object",
        "date",
        "datetime",
        "decimal",
        "dict",
        "float",
        "fraction",
        "int",
        "ip_range",
        "ip",
        "none",
        "pt_model",
        "string_secret",
        "string",
        "url",
        "time",
        "timedelta",
    ),
)
def test_empty_type_expression_rejected(field_name: str) -> None:
    """Require a nonempty expression for every configured Arrow type."""
    with pytest.raises(
        ValidationError, match="String should have at least 1 character"
    ):
        TestPtPyArrowConfigFactory.build_minimal(**{f"default_{field_name}_type": ""})


def test_pyarrow_config_frozen() -> None:
    """Prevent mutation of shared converter defaults."""
    config = TestPtPyArrowConfigFactory.build_minimal()
    with pytest.raises(ValidationError, match="frozen"):
        config.default_int_type = "pa.int32()"


def test_invalid_collection_type_rejected() -> None:
    """Reject arbitrary list factory names."""
    with pytest.raises(ValidationError, match="Input should be"):
        TestPtPyArrowConfigFactory.build_minimal(
            default_pt_model_collection_type="array"
        )
