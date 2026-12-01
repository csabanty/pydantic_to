"""Tests for pydantic_to.dtos.pt_config_fields."""

from __future__ import annotations

import pytest

from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    PtExampleStatusEnum,
    PtSkipFieldsExampleDataclass,
    PtSkipFieldsExampleModel,
    TestPydanticToFieldsConfigFactory,
)


@pytest.mark.parametrize(
    ("field_name", "expected"),
    [
        ("_PtSkipFieldsExampleModel__private_value", True),
        ("__dunder_value__", True),
        ("__private_value", True),
        ("_protected_value", True),
        ("not_a_model_field", True),
        ("public_value", False),
    ],
)
def test_should_skip_field_defaults(field_name: str, expected: bool) -> None:
    """should_skip_field should apply default protected/private/dunder/non-model skips."""
    config = TestPydanticToFieldsConfigFactory.build()

    assert config.should_skip_field(field_name, PtSkipFieldsExampleModel) is expected


def test_should_skip_field_flags_disabled() -> None:
    """should_skip_field should honor disabled skip flags."""
    config = TestPydanticToFieldsConfigFactory.build(
        skip_dunder_vars=False,
        skip_non_model_fields=False,
        skip_private_vars=False,
        skip_protected_vars=False,
    )

    assert config.should_skip_field("public_value", PtSkipFieldsExampleModel) is False
    assert (
        config.should_skip_field("_protected_value", PtSkipFieldsExampleModel) is False
    )
    assert (
        config.should_skip_field("__private_value", PtSkipFieldsExampleModel) is False
    )
    assert (
        config.should_skip_field(
            "_PtSkipFieldsExampleModel__private_value", PtSkipFieldsExampleModel
        )
        is False
    )
    assert (
        config.should_skip_field("__dunder_value__", PtSkipFieldsExampleModel) is False
    )
    assert (
        config.should_skip_field("not_a_model_field", PtSkipFieldsExampleModel) is False
    )


@pytest.mark.parametrize(
    ("field_name", "expected"),
    [
        ("ACTIVE", False),
        ("CLOSED", False),
        ("NOT_A_MEMBER", True),
        ("_INTERNAL", True),
    ],
)
def test_should_skip_field_enum_defaults(field_name: str, expected: bool) -> None:
    """should_skip_field should apply protected/non-member skips to Enum names."""
    config = TestPydanticToFieldsConfigFactory.build()

    assert config.should_skip_field(field_name, PtExampleStatusEnum) is expected


def test_should_skip_field_enum_flags_disabled() -> None:
    """should_skip_field should keep Enum members when skip flags are disabled."""
    config = TestPydanticToFieldsConfigFactory.build(
        skip_non_model_fields=False,
        skip_protected_vars=False,
    )

    assert config.should_skip_field("ACTIVE", PtExampleStatusEnum) is False
    assert config.should_skip_field("_INTERNAL", PtExampleStatusEnum) is False
    assert config.should_skip_field("NOT_A_MEMBER", PtExampleStatusEnum) is False


@pytest.mark.parametrize(
    ("field_name", "expected"),
    [
        ("_protected_value", True),
        ("class_var_value", True),
        ("init_var_value", True),
        ("not_a_dataclass_field", True),
        ("public_value", False),
    ],
)
def test_should_skip_field_dataclass_defaults(field_name: str, expected: bool) -> None:
    """should_skip_field should apply protected/non-field skips to dataclass names."""
    config = TestPydanticToFieldsConfigFactory.build()

    assert (
        config.should_skip_field(field_name, PtSkipFieldsExampleDataclass) is expected
    )


def test_should_skip_field_dataclass_flags_disabled() -> None:
    """should_skip_field should keep dataclass names when skip flags are disabled."""
    config = TestPydanticToFieldsConfigFactory.build(
        skip_non_model_fields=False,
        skip_protected_vars=False,
    )

    assert (
        config.should_skip_field("public_value", PtSkipFieldsExampleDataclass) is False
    )
    assert (
        config.should_skip_field("_protected_value", PtSkipFieldsExampleDataclass)
        is False
    )
    assert (
        config.should_skip_field("class_var_value", PtSkipFieldsExampleDataclass)
        is False
    )
    assert (
        config.should_skip_field("init_var_value", PtSkipFieldsExampleDataclass)
        is False
    )
    assert (
        config.should_skip_field("not_a_dataclass_field", PtSkipFieldsExampleDataclass)
        is False
    )


def test_should_skip_field_rejects_unsupported_class() -> None:
    """should_skip_field should reject classes that are not BaseModel/dataclass/Enum."""
    config = TestPydanticToFieldsConfigFactory.build()

    with pytest.raises(
        TypeError,
        match=r"Expected BaseModel, dataclass, or Enum class; got <class 'object'>",
    ):
        config.should_skip_field("value", object)
