"""Tests for pydantic_to.pt_config.pt_config_fields."""

from __future__ import annotations

from typing import Any

import pytest
from pydantic import ValidationError

from pydantic_to_fixtures import (
    AdvancedComputedModel,
    SupportedExampleTypedDict,
    SupportedInheritedTypedDict,
)
from pydantic_to_fixtures.fixture_pt_types import (
    PtExampleStatusEnum,
    PtSkipFieldsExampleDataclass,
    PtSkipFieldsExampleModel,
)
from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    TestPtFieldsConfigFactory,
    TestPtFieldSupplementInputFactory,
)


@pytest.mark.parametrize(
    ("field_name", "expected"),
    (
        ("cached_name", False),
        ("displayName", True),
        ("first", False),
        ("full_name", False),
        ("has_name", False),
        ("name_length", False),
        ("name_lengths", False),
        ("ordinary_property", True),
        ("short_name_length", False),
    ),
)
def test_should_skip_field_computed(field_name: str, *, expected: bool) -> None:
    """Computed names survive default filtering while aliases and ordinary properties do not."""
    config = TestPtFieldsConfigFactory.build_minimal()

    assert config.should_skip_field(field_name, AdvancedComputedModel) is expected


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
    config = TestPtFieldsConfigFactory.build_minimal()

    assert config.should_skip_field(field_name, PtSkipFieldsExampleModel) is expected


def test_should_skip_field_flags_disabled() -> None:
    """should_skip_field and field_supplement_func should honor build_with_custom_overrides."""
    config = TestPtFieldsConfigFactory.build_with_custom_overrides()

    assert config.field_supplement_func is not None
    assert config.field_supplement_func(
        TestPtFieldSupplementInputFactory.build(field_name="score", type_hint=float)
    ) == {
        f"score{TestPtFieldsConfigFactory.CUSTOM_OVERRIDE_SUPPLEMENT_SUFFIX}": (
            TestPtFieldsConfigFactory.CUSTOM_OVERRIDE_SUPPLEMENT_MAPPING
        )
    }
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
        ("__dunder_value__", True),
        ("__private_value", True),
        ("_PtSkipFieldsExampleModel__private_value", True),
        ("_protected_value", True),
        ("not_a_model_field", False),
        ("public_value", False),
    ],
)
def test_should_skip_field_name_rules_without_model_field_check(
    field_name: str, expected: bool
) -> None:
    """should_skip_field should enforce dunder/private/protected rules when skip_non_model_fields is False."""
    config = TestPtFieldsConfigFactory.build_minimal(skip_non_model_fields=False)

    assert config.should_skip_field(field_name, PtSkipFieldsExampleModel) is expected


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
    config = TestPtFieldsConfigFactory.build_minimal()

    assert config.should_skip_field(field_name, PtExampleStatusEnum) is expected


def test_should_skip_field_enum_flags_disabled() -> None:
    """should_skip_field should keep Enum members when skip flags are disabled."""
    config = TestPtFieldsConfigFactory.build_minimal(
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
    config = TestPtFieldsConfigFactory.build_minimal()

    assert (
        config.should_skip_field(field_name, PtSkipFieldsExampleDataclass) is expected
    )


def test_should_skip_field_dataclass_flags_disabled() -> None:
    """should_skip_field should keep dataclass names when skip flags are disabled."""
    config = TestPtFieldsConfigFactory.build_minimal(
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


@pytest.mark.parametrize("bad_input", (object,))
def test_should_skip_field_rejects_unsupported_class(bad_input: Any) -> None:
    """should_skip_field should reject classes that are not BaseModel/dataclass/Enum."""
    config = TestPtFieldsConfigFactory.build_minimal()

    with pytest.raises(
        TypeError,
        match=r"Expected BaseModel, dataclass, TypedDict, or Enum class; got <class 'object'>",
    ):
        config.should_skip_field("value", bad_input)


@pytest.mark.parametrize(
    ("model_class", "field_name", "expected"),
    (
        (SupportedExampleTypedDict, "x", False),
        (SupportedExampleTypedDict, "missing", True),
        (SupportedInheritedTypedDict, "age", False),
        (SupportedInheritedTypedDict, "annotated_optional", False),
        (SupportedInheritedTypedDict, "annotated_required", False),
        (SupportedInheritedTypedDict, "inherited_optional", False),
        (SupportedInheritedTypedDict, "name", False),
        (SupportedInheritedTypedDict, "nullable", False),
        (SupportedInheritedTypedDict, "missing", True),
    ),
)
def test_should_skip_field_typed_dict(
    model_class: type, field_name: str, *, expected: bool
) -> None:
    """Declared TypedDict keys survive filtering regardless of key presence or inheritance."""
    config = TestPtFieldsConfigFactory.build_minimal()

    assert config.should_skip_field(field_name, model_class) is expected


def test_field_supplement_input_validation() -> None:
    """Supplement callbacks receive the declared field name and resolved annotation."""
    values = {"field_name": "revenue", "type_hint": float}
    context = TestPtFieldSupplementInputFactory.build(
        field_name="revenue", type_hint=float
    )

    assert context.model_dump() == values
    with pytest.raises(ValidationError, match="Instance is frozen"):
        context.field_name = "replacement"

    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        TestPtFieldSupplementInputFactory.build(
            field_name="revenue", type_hint=float, unknown_context="unsupported"
        )

    assert {
        name: field.examples for name, field in type(context).model_fields.items()
    } == {
        "field_name": ["revenue", "username", "market_cap"],
        "type_hint": ["float", "Decimal | None", "list[str]"],
    }
    assert all(field.description for field in type(context).model_fields.values())
