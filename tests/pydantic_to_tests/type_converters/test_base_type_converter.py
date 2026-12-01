"""Tests for pydantic_to.type_converters.base_type_converter.BaseTypeConverter."""

from __future__ import annotations

from typing import Any, Final

import pytest

from pydantic_to.dtos.internal_dtos import PtType
from pydantic_to_fixtures.pt_supported_type_cases import (
    PT_SUPPORTED_DATACLASS_TYPE_CASES,
    PT_SUPPORTED_TYPE_CASES,
    PtSupportedTypeCase,
)
from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    PtNestedExampleModel,
    TestBaseTypeConverterFactory,
    TestPydanticToFileConfigFactory,
)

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
    PtType.URL: "fake-url",
}


@pytest.mark.parametrize(
    ("type_hint", "expected"),
    [
        (Any, "fake-any"),
        (PtNestedExampleModel, "fake-model[PtNestedExampleModel]"),
        (bool, "fake-bool"),
        (dict[str, int], "fake-dict[fake-str, fake-int]"),
        (float, "fake-float"),
        (int, "fake-int"),
        (int | None, "fake-int"),
        (list[str], "fake-list[fake-str]"),
        (str, "fake-str"),
    ],
)
def test_convert_type_hint(type_hint: object, expected: str) -> None:
    """convert_type_hint should unwrap optionals and dispatch every PtType hook."""
    config = TestPydanticToFileConfigFactory.build()

    with TestBaseTypeConverterFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(type_hint, config) == expected


@pytest.mark.parametrize(
    "case",
    PT_SUPPORTED_TYPE_CASES,
    ids=[case.field_name for case in PT_SUPPORTED_TYPE_CASES],
)
def test_convert_type_hint_supported_registry(case: PtSupportedTypeCase) -> None:
    """convert_type_hint should dispatch each registry type to its PtType hook."""
    config = TestPydanticToFileConfigFactory.build_supported_types_example()
    expected_prefix = _FAKE_BY_PT_TYPE[case.pt_type]

    with TestBaseTypeConverterFactory.yield_fixture_unpatched() as converter:
        converted = converter.convert_type_hint(case.python_type, config)

    # Structured hooks (list/dict/model) append "[...]" detail after the fake prefix.
    assert converted == expected_prefix or converted.startswith(f"{expected_prefix}[")


@pytest.mark.parametrize(
    "case",
    PT_SUPPORTED_DATACLASS_TYPE_CASES,
    ids=[case.field_name for case in PT_SUPPORTED_DATACLASS_TYPE_CASES],
)
def test_convert_type_hint_supported_dataclass_registry(
    case: PtSupportedTypeCase,
) -> None:
    """convert_type_hint should dispatch each dataclass-registry type to its PtType hook."""
    config = TestPydanticToFileConfigFactory.build_supported_dataclass_types_example()
    expected_prefix = _FAKE_BY_PT_TYPE[case.pt_type]

    with TestBaseTypeConverterFactory.yield_fixture_unpatched() as converter:
        converted = converter.convert_type_hint(case.python_type, config)

    assert converted == expected_prefix or converted.startswith(f"{expected_prefix}[")
