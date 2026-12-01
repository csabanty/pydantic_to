"""Tests for pydantic_to.type_converters.type_converter_typescript.TypeConverterTypescript."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date, datetime
from decimal import Decimal
from typing import Any

import pytest
from pydantic import AnyUrl

from pydantic_to_fixtures.pt_supported_type_cases import (
    PT_SUPPORTED_DATACLASS_TYPE_CASES,
    PT_SUPPORTED_TYPE_CASES,
    PtSupportedTypeCase,
)
from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    PtNestedExampleDataclass,
    PtNestedExampleModel,
    TestPydanticToFileConfigFactory,
    TestTypeConverterTypescriptFactory,
)


@pytest.mark.parametrize(
    ("type_hint", "expected"),
    [
        (Any, "unknown"),
        (AnyUrl, "string"),
        (Decimal, "string"),
        (Mapping[str, list[bool]], "Record<string, boolean[]>"),
        (PtNestedExampleDataclass, "PtNestedExampleDataclass"),
        (PtNestedExampleModel, "PtNestedExampleModel"),
        (bool, "boolean"),
        (date, "string"),
        (datetime, "string"),
        (dict[str, int], "Record<string, number>"),
        (float, "number"),
        (int, "number"),
        (list[PtNestedExampleDataclass], "PtNestedExampleDataclass[]"),
        (list[PtNestedExampleModel], "PtNestedExampleModel[]"),
        (list[int | None], "number[]"),
        (list[list[bool]], "boolean[][]"),
        (list[str], "string[]"),
        (str, "string"),
        (str | None, "string"),
    ],
)
def test_convert_type_hint(type_hint: object, expected: str) -> None:
    """convert_type_hint should format lists, dicts, models, Any, and scalars for TS."""
    config = TestPydanticToFileConfigFactory.build()

    with TestTypeConverterTypescriptFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(type_hint, config) == expected


@pytest.mark.parametrize(
    "case",
    PT_SUPPORTED_TYPE_CASES,
    ids=[case.field_name for case in PT_SUPPORTED_TYPE_CASES],
)
def test_convert_type_hint_supported_registry(case: PtSupportedTypeCase) -> None:
    """convert_type_hint should emit each registry typescript_type."""
    config = TestPydanticToFileConfigFactory.build_supported_types_example()

    with TestTypeConverterTypescriptFactory.yield_fixture_unpatched() as converter:
        assert (
            converter.convert_type_hint(case.python_type, config)
            == case.typescript_type
        )


@pytest.mark.parametrize(
    "case",
    PT_SUPPORTED_DATACLASS_TYPE_CASES,
    ids=[case.field_name for case in PT_SUPPORTED_DATACLASS_TYPE_CASES],
)
def test_convert_type_hint_supported_dataclass_registry(
    case: PtSupportedTypeCase,
) -> None:
    """convert_type_hint should emit each dataclass-registry typescript_type."""
    config = TestPydanticToFileConfigFactory.build_supported_dataclass_types_example()

    with TestTypeConverterTypescriptFactory.yield_fixture_unpatched() as converter:
        assert (
            converter.convert_type_hint(case.python_type, config)
            == case.typescript_type
        )
