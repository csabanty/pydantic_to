"""Tests for pydantic_to.type_converters.base_type_converter.BaseTypeConverter."""

from __future__ import annotations

import sys
from collections.abc import Callable
from contextlib import AbstractContextManager, nullcontext
from typing import Any, Final

import pytest

if sys.version_info >= (3, 15):
    from typing import TypeForm
else:
    from typing_extensions import TypeForm

from typing_slop import get_type_hint

from pydantic_to.dtos.internal_dtos import PtType
from pydantic_to.pt_config.pt_config import PtFileConfig
from pydantic_to.type_converters.base_type_converter import BaseTypeConverter
from pydantic_to_fixtures.fixture_pt_types import (
    PtNestedExampleDataclass,
    PtNestedExampleModel,
)
from pydantic_to_fixtures.fixture_typed_dict import SupportedTypesTypedDict
from pydantic_to_fixtures.pt_supported_type_cases import (
    PT_SUPPORTED_DATACLASS_TYPE_CASES,
    PT_SUPPORTED_TYPE_CASES,
    PtSupportedTypeCase,
)
from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    TestPtFileConfigFactory,
    yield_patch_base_type_converter_no_structured_models,
    yield_patch_base_type_converter_pt_type,
)


class _FakeTypeConverterForTests(BaseTypeConverter[str]):
    """Concrete BaseTypeConverter with distinct fake strings for dispatch tests."""

    def _convert_any_type_hint(
        self, type_hint: TypeForm[object], config: PtFileConfig
    ) -> str:
        """Return a fake any marker string for dispatch tests."""
        return "fake-any"

    def _convert_bool_type_hint(
        self, type_hint: TypeForm[object], config: PtFileConfig
    ) -> str:
        """Return a fake bool marker string for dispatch tests."""
        return "fake-bool"

    def _convert_bytes_type_hint(
        self, type_hint: TypeForm[object], config: PtFileConfig
    ) -> str:
        """Return a fake bytes marker string for dispatch tests."""
        return "fake-bytes"

    def _convert_callable_type_hint(
        self, type_hint: TypeForm[object], config: PtFileConfig
    ) -> str:
        """Return a fake callable marker string for dispatch tests."""
        return "fake-callable"

    def _convert_complex_type_hint(
        self, type_hint: TypeForm[object], config: PtFileConfig
    ) -> str:
        """Return a fake complex marker string for dispatch tests."""
        return "fake-complex"

    def _convert_custom_object_type_hint(
        self, type_hint: TypeForm[object], config: PtFileConfig
    ) -> str:
        """Return a fake custom-object marker string for dispatch tests."""
        return "fake-custom-object"

    def _convert_date_type_hint(
        self, type_hint: TypeForm[object], config: PtFileConfig
    ) -> str:
        """Return a fake date marker string for dispatch tests."""
        return "fake-date"

    def _convert_datetime_type_hint(
        self, type_hint: TypeForm[object], config: PtFileConfig
    ) -> str:
        """Return a fake datetime marker string for dispatch tests."""
        return "fake-datetime"

    def _convert_decimal_type_hint(
        self, type_hint: TypeForm[object], config: PtFileConfig
    ) -> str:
        """Return a fake decimal marker string for dispatch tests."""
        return "fake-decimal"

    def _convert_dict_type_hint(
        self, type_hint: TypeForm[object], config: PtFileConfig
    ) -> str:
        """Return a fake dict marker string for structured-dispatch tests."""
        return (
            f"fake-dict[{self.convert_type_hint(get_type_hint.get_mapping_key_type_hint(type_hint), config)}, "
            f"{self.convert_type_hint(get_type_hint.get_mapping_value_type_hint(type_hint), config)}]"
        )

    def _convert_enum_type_hint(
        self, type_hint: TypeForm[object], config: PtFileConfig
    ) -> str:
        """Return a fake enum marker string for dispatch tests."""
        return "fake-enum"

    def _convert_float_type_hint(
        self, type_hint: TypeForm[object], config: PtFileConfig
    ) -> str:
        """Return a fake float marker string for dispatch tests."""
        return "fake-float"

    def _convert_fraction_type_hint(
        self, type_hint: TypeForm[object], config: PtFileConfig
    ) -> str:
        """Return a fake fraction marker string for dispatch tests."""
        return "fake-fraction"

    def _convert_int_type_hint(
        self, type_hint: TypeForm[object], config: PtFileConfig
    ) -> str:
        """Return a fake int marker string for dispatch tests."""
        return "fake-int"

    def _convert_ip_type_hint(
        self, type_hint: TypeForm[object], config: PtFileConfig
    ) -> str:
        """Return a fake IP marker string for dispatch tests."""
        return "fake-ip"

    def _convert_ip_range_type_hint(
        self, type_hint: TypeForm[object], config: PtFileConfig
    ) -> str:
        """Return a fake IP range marker string for dispatch tests."""
        return "fake-ip-range"

    def _convert_list_type_hint(
        self, type_hint: TypeForm[object], config: PtFileConfig
    ) -> str:
        """Return a fake list marker string for structured-dispatch tests."""
        return f"fake-list[{self.convert_type_hint(get_type_hint.get_list_like_type_hint(type_hint), config)}]"

    def _convert_literal_type_hint(
        self, type_hint: TypeForm[object], config: PtFileConfig
    ) -> str:
        """Return a fake literal marker string for dispatch tests."""
        return "fake-literal"

    def _convert_none_type_hint(
        self, type_hint: TypeForm[object], config: PtFileConfig
    ) -> str:
        """Return a fake null marker string for dispatch tests."""
        return "fake-none"

    def _convert_pt_model_type_hint(
        self, type_hint: TypeForm[object], config: PtFileConfig
    ) -> str:
        """Return a fake model marker string for structured-dispatch tests."""
        return f"fake-model[{self._model_class_from_type_hint(type_hint).__name__}]"

    def _convert_set_type_hint(
        self, type_hint: TypeForm[object], config: PtFileConfig
    ) -> str:
        """Return a fake set marker string for structured-dispatch tests."""
        return f"fake-set[{self.convert_type_hint(get_type_hint.get_set_type_hint(type_hint), config)}]"

    def _convert_str_type_hint(
        self, type_hint: TypeForm[object], config: PtFileConfig
    ) -> str:
        """Return a fake str marker string for dispatch tests."""
        return "fake-str"

    def _convert_str_secret_type_hint(
        self, type_hint: TypeForm[object], config: PtFileConfig
    ) -> str:
        """Return a fake secret marker string for dispatch tests."""
        return "fake-secret-str"

    def _convert_url_type_hint(
        self, type_hint: TypeForm[object], config: PtFileConfig
    ) -> str:
        """Return a fake url marker string for dispatch tests."""
        return "fake-url"


class TestBaseTypeConverterFactory:
    """Build a small concrete BaseTypeConverter fake for this module only."""

    @classmethod
    def yield_fixture_unpatched(
        cls,
    ) -> AbstractContextManager[_FakeTypeConverterForTests]:
        """Yield a concrete BaseTypeConverter stub."""
        return nullcontext(_FakeTypeConverterForTests())


_FAKE_BY_PT_TYPE: Final[dict[PtType, str]] = {
    PtType.ANY: "fake-any",
    PtType.BOOL: "fake-bool",
    PtType.BYTES: "fake-bytes",
    PtType.CALLABLE: "fake-callable",
    PtType.COMPLEX: "fake-complex",
    PtType.CUSTOM_OBJECT: "fake-custom-object",
    PtType.DATACLASS: "fake-model",
    PtType.DATE: "fake-date",
    PtType.DATETIME: "fake-datetime",
    PtType.DECIMAL: "fake-decimal",
    PtType.DICT: "fake-dict",
    PtType.ENUM: "fake-enum",
    PtType.FLOAT: "fake-float",
    PtType.FRACTION: "fake-fraction",
    PtType.INT: "fake-int",
    PtType.IP: "fake-ip",
    PtType.IP_RANGE: "fake-ip-range",
    PtType.LIST: "fake-list",
    PtType.LITERAL: "fake-literal",
    PtType.NONE: "fake-none",
    PtType.PYDANTIC_MODEL: "fake-model",
    PtType.SET: "fake-set",
    PtType.STR: "fake-str",
    PtType.STR_SECRET: "fake-secret-str",
    PtType.STR_SERIALIZED: "fake-str",
    PtType.TYPED_DICT: "fake-model",
    PtType.URL: "fake-url",
}


@pytest.mark.parametrize(
    ("type_hint", "expected"),
    [
        (Any, "fake-any"),
        (PtNestedExampleModel, "fake-model[PtNestedExampleModel]"),
        (bool, "fake-bool"),
        (bool | int, "fake-int"),
        (bool | int | float | None, "fake-float"),
        (dict[str, int], "fake-dict[fake-str, fake-int]"),
        (float, "fake-float"),
        (int, "fake-int"),
        (int | None, "fake-int"),
        (int | float | None, "fake-float"),
        (int | str, "fake-str"),
        (int | str | None, "fake-str"),
        (list[int] | list[str], "fake-custom-object"),
        (list[str], "fake-list[fake-str]"),
        (str, "fake-str"),
        (str | int | None, "fake-str"),
    ],
)
def test_convert_type_hint(type_hint: TypeForm[object], expected: str) -> None:
    """convert_type_hint should unwrap optionals and dispatch every PtType hook."""
    config = TestPtFileConfigFactory.build()

    with TestBaseTypeConverterFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(type_hint, config) == expected


@pytest.mark.parametrize(
    "case",
    PT_SUPPORTED_DATACLASS_TYPE_CASES,
    ids=[case.field_name for case in PT_SUPPORTED_DATACLASS_TYPE_CASES],
)
def test_convert_type_hint_supported_dataclass_registry(
    case: PtSupportedTypeCase,
) -> None:
    """convert_type_hint should dispatch each dataclass-registry type to its PtType hook."""
    config = TestPtFileConfigFactory.build_supported_dataclass_types_example()
    expected_prefix = (
        "fake-model"
        if case.field_name
        in {
            "discriminated_union",
            "union_models",
        }
        else _FAKE_BY_PT_TYPE[case.pt_type]
    )

    with TestBaseTypeConverterFactory.yield_fixture_unpatched() as converter:
        converted = converter.convert_type_hint(case.python_type, config)

    assert converted == expected_prefix or converted.startswith(f"{expected_prefix}[")


@pytest.mark.parametrize(
    "case",
    PT_SUPPORTED_TYPE_CASES,
    ids=[case.field_name for case in PT_SUPPORTED_TYPE_CASES],
)
def test_convert_type_hint_supported_registry(case: PtSupportedTypeCase) -> None:
    """convert_type_hint should dispatch each registry type to its PtType hook."""
    config = TestPtFileConfigFactory.build_supported_types_example()
    expected_prefix = (
        "fake-model"
        if case.field_name
        in {
            "discriminated_union",
            "union_models",
        }
        else _FAKE_BY_PT_TYPE[case.pt_type]
    )

    with TestBaseTypeConverterFactory.yield_fixture_unpatched() as converter:
        converted = converter.convert_type_hint(case.python_type, config)

    # Structured hooks (list/dict/model) append "[...]" detail after the fake prefix.
    assert converted == expected_prefix or converted.startswith(f"{expected_prefix}[")


@pytest.mark.parametrize(
    ("type_hint", "expected"),
    [
        (PtNestedExampleDataclass, "fake-model[PtNestedExampleDataclass]"),
        (PtNestedExampleModel, "fake-model[PtNestedExampleModel]"),
        (SupportedTypesTypedDict, "fake-model[SupportedTypesTypedDict]"),
    ],
)
def test_convert_type_hint_direct_model_pt_type_fallback(
    type_hint: TypeForm[object],
    expected: str,
) -> None:
    """convert_type_hint should dispatch DATACLASS, PYDANTIC_MODEL, and TYPED_DICT via PtType."""
    config = TestPtFileConfigFactory.build()

    with (
        yield_patch_base_type_converter_no_structured_models(),
        TestBaseTypeConverterFactory.yield_fixture_unpatched() as converter,
    ):
        assert converter.convert_type_hint(type_hint, config) == expected


def test_convert_type_hint_unexpected_pt_type_raises() -> None:
    """convert_type_hint should raise NotImplementedError for an unexpected PtType."""
    config = TestPtFileConfigFactory.build()

    with (
        yield_patch_base_type_converter_no_structured_models(),
        yield_patch_base_type_converter_pt_type("unexpected"),
        TestBaseTypeConverterFactory.yield_fixture_unpatched() as converter,
        pytest.raises(NotImplementedError, match="Unexpected PtType"),
    ):
        converter.convert_type_hint(str, config)


@pytest.mark.parametrize(
    "abstract_method",
    [
        BaseTypeConverter._convert_any_type_hint,
        BaseTypeConverter._convert_bool_type_hint,
        BaseTypeConverter._convert_bytes_type_hint,
        BaseTypeConverter._convert_callable_type_hint,
        BaseTypeConverter._convert_complex_type_hint,
        BaseTypeConverter._convert_custom_object_type_hint,
        BaseTypeConverter._convert_date_type_hint,
        BaseTypeConverter._convert_datetime_type_hint,
        BaseTypeConverter._convert_decimal_type_hint,
        BaseTypeConverter._convert_dict_type_hint,
        BaseTypeConverter._convert_enum_type_hint,
        BaseTypeConverter._convert_float_type_hint,
        BaseTypeConverter._convert_fraction_type_hint,
        BaseTypeConverter._convert_int_type_hint,
        BaseTypeConverter._convert_ip_type_hint,
        BaseTypeConverter._convert_ip_range_type_hint,
        BaseTypeConverter._convert_list_type_hint,
        BaseTypeConverter._convert_literal_type_hint,
        BaseTypeConverter._convert_none_type_hint,
        BaseTypeConverter._convert_pt_model_type_hint,
        BaseTypeConverter._convert_set_type_hint,
        BaseTypeConverter._convert_str_type_hint,
        BaseTypeConverter._convert_str_secret_type_hint,
        BaseTypeConverter._convert_url_type_hint,
    ],
)
def test_base_abstract_methods_raise_not_implemented(
    abstract_method: Callable[
        [BaseTypeConverter[str], TypeForm[object], PtFileConfig], str
    ],
) -> None:
    """BaseTypeConverter abstract conversion hooks should raise NotImplementedError."""
    config = TestPtFileConfigFactory.build()

    with (
        TestBaseTypeConverterFactory.yield_fixture_unpatched() as converter,
        pytest.raises(NotImplementedError),
    ):
        abstract_method(converter, str, config)
