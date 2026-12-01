"""Tests for pydantic_to.dtos.pt_config_constants."""

from __future__ import annotations

from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    TestPydanticToConstantsFileConfigFactory,
)


def test_name_transform_func() -> None:
    """name_transform_func should uppercase and sanitize paths by default."""
    config = TestPydanticToConstantsFileConfigFactory.build()

    assert config.name_transform_func("user.username") == "USER__USERNAME"
    assert (
        config.name_transform_func("company.employees.full_name")
        == "COMPANY__EMPLOYEES__FULL_NAME"
    )
    assert config.name_transform_func("metrics[0].value") == "METRICS_0___VALUE"


def test_name_transform_func_with_override() -> None:
    """name_transform_func should apply name_transform_override_func when configured."""

    def _override(raw_value: str, transformed_value: str) -> str:
        if raw_value.startswith("user_"):
            # Strip USER_ everywhere so nested names like user_email become EMAIL.
            return transformed_value.replace("USER_", "").replace("_DATA__", "__")
        return transformed_value

    config = TestPydanticToConstantsFileConfigFactory.build(
        name_transform_override_func=_override
    )

    assert (
        config.name_transform_func("user_profile_data.user_email") == "PROFILE__EMAIL"
    )
    assert (
        config.name_transform_func("company.employees.full_name")
        == "COMPANY__EMPLOYEES__FULL_NAME"
    )
