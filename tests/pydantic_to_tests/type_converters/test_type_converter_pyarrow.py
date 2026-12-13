"""Tests for PyArrow type expressions, annotations, and nullability."""

from __future__ import annotations

import ast
import importlib
import sys
from collections.abc import Callable
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from fractions import Fraction
from functools import reduce
from importlib.util import module_from_spec, spec_from_file_location
from ipaddress import IPv4Address, IPv4Network
from operator import or_
from pathlib import Path
from typing import Annotated, Any, Literal, cast

import pytest
from pydantic import AnyUrl, SecretStr
from typing_extensions import NotRequired, Required
from typing_slop import is_type_hint

if sys.version_info >= (3, 15):
    from typing import TypeForm
else:
    from typing_extensions import TypeForm

from pydantic_to.pt_custom_annotations import (
    PtPyArrowDictionaryField,
    PtPyArrowLargeListField,
    PtPyArrowLargeStringField,
    PtPyArrowStringField,
)
from pydantic_to_fixtures.fixture_pt_types import (
    PtCustomOpaqueType,
    PtNestedExampleModel,
    PtPyArrowOtherStringField,
    PtPyArrowSizedBinaryField,
    PyArrowInvalidStringAlias,
    PyArrowNullableAlias,
    PyArrowNullableEnum,
)
from pydantic_to_fixtures.pt_supported_type_cases import (
    PT_SUPPORTED_DATACLASS_TYPE_CASES,
    PT_SUPPORTED_TYPE_CASES,
    PtSupportedTypeCase,
)
from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    TestPtFileConfigFactory,
    TestPtPyArrowConfigFactory,
    TestTypeConverterPyArrowFactory,
)


@pytest.mark.parametrize(
    "case", PT_SUPPORTED_TYPE_CASES, ids=lambda case: case.field_name
)
def test_convert_supported_types(case: PtSupportedTypeCase) -> None:
    """Match explicit expected outputs across the entire shared supported-type matrix."""
    config = TestPtFileConfigFactory.build_minimal()
    with TestTypeConverterPyArrowFactory.yield_fixture_unpatched() as converter:
        assert (
            converter.convert_type_hint(case.python_type, config) == case.pyarrow_type
        )


@pytest.mark.parametrize(
    "case", PT_SUPPORTED_DATACLASS_TYPE_CASES, ids=lambda case: case.field_name
)
def test_convert_supported_dataclass_types(case: PtSupportedTypeCase) -> None:
    """Cover the dataclass-root type matrix with independent expected expressions."""
    config = TestPtFileConfigFactory.build_minimal()
    with TestTypeConverterPyArrowFactory.yield_fixture_unpatched() as converter:
        assert (
            converter.convert_type_hint(case.python_type, config) == case.pyarrow_type
        )


@pytest.mark.parametrize(
    ("type_hint", "expected"),
    (
        (list[int | None], "pa.list_(pa.field('item', pa.int64(), nullable=True))"),
        (
            dict[str, int | None],
            "pa.map_(pa.string(), cast('Any', pa.field('value', pa.int64(), nullable=True)))",
        ),
        (
            Annotated[str, PtPyArrowLargeStringField, PtPyArrowDictionaryField],
            "pa.dictionary(pa.int32(), pa.large_string())",
        ),
        (
            list[Annotated[str, PtPyArrowDictionaryField]],
            "pa.list_(pa.field('item', pa.dictionary(pa.int32(), pa.string()), nullable=False))",
        ),
        (
            Annotated[list[int | None], PtPyArrowLargeListField],
            "pa.large_list(pa.field('item', pa.int64(), nullable=True))",
        ),
        (
            Annotated[int, "metadata"] | Annotated[str, PtPyArrowDictionaryField],
            "pa.dense_union([pa.field('member_0', pa.int64()), pa.field('member_1', pa.dictionary(pa.int32(), pa.string()))])",
        ),
        (
            Literal[1, "a", None],  # noqa: PYI061 - exercise a Literal null branch.
            "pa.dense_union([pa.field('member_0', pa.int64()), pa.field('member_1', pa.string())])",
        ),
    ),
)
def test_convert_nested_and_annotated_types(
    type_hint: TypeForm[object], expected: str
) -> None:
    """Preserve nested annotations, nullable values, and heterogeneous union members."""
    config = TestPtFileConfigFactory.build_minimal()
    with TestTypeConverterPyArrowFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(type_hint, config) == expected


@pytest.mark.parametrize(
    ("type_hint", "field_name"),
    (
        (Any, "any"),
        (bool, "bool"),
        (bytes, "bytes"),
        (Callable[..., object], "callable"),
        (complex, "complex"),
        (PtCustomOpaqueType, "custom_object"),
        (date, "date"),
        (datetime, "datetime"),
        (time, "time"),
        (timedelta, "timedelta"),
        (Decimal, "decimal"),
        (dict[str, int], "dict"),
        (float, "float"),
        (Fraction, "fraction"),
        (int, "int"),
        (IPv4Address, "ip"),
        (IPv4Network, "ip_range"),
        (type(None), "none"),
        (PtNestedExampleModel, "pt_model"),
        (str, "string"),
        (SecretStr, "string_secret"),
        (AnyUrl, "url"),
    ),
)
def test_configured_type_defaults(type_hint: TypeForm[object], field_name: str) -> None:
    """Honor every scalar and replacement config setting independently."""
    arrow_config = TestPtPyArrowConfigFactory.build_minimal(
        **{f"default_{field_name}_type": "pa.binary()"}
    )
    config = TestPtFileConfigFactory.build_minimal(pyarrow_config=arrow_config)
    with TestTypeConverterPyArrowFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(type_hint, config) == "pa.binary()"


def test_model_collection_setting() -> None:
    """Use named model schemas through collections without altering scalar lists."""
    config = TestPtFileConfigFactory.build_minimal(
        pyarrow_config=TestPtPyArrowConfigFactory.build_minimal(
            default_pt_model_collection_type="large_list"
        )
    )
    with TestTypeConverterPyArrowFactory.yield_fixture_unpatched() as converter:
        assert (
            converter.convert_type_hint(list[PtNestedExampleModel], config)
            == "pa.large_list(pa.field('item', pa.struct(list(PT_NESTED_EXAMPLE_MODEL_PYARROW_SCHEMAS)), nullable=False))"
        )
        assert (
            converter.convert_type_hint(list[int], config)
            == "pa.list_(pa.field('item', pa.int64(), nullable=False))"
        )


@pytest.mark.parametrize("type_hint", (dict[int | None, str], dict[Any, int]))
def test_nullable_map_keys_rejected(type_hint: TypeForm[object]) -> None:
    """Arrow map keys must never permit nulls."""
    config = TestPtFileConfigFactory.build_minimal()
    with (
        TestTypeConverterPyArrowFactory.yield_fixture_unpatched() as converter,
        pytest.raises(ValueError, match="map keys cannot be nullable"),
    ):
        converter.convert_type_hint(type_hint, config)


def test_conflicting_annotations_rejected() -> None:
    """Require a single replacement and allow stacking modifiers separately."""
    config = TestPtFileConfigFactory.build_minimal()
    with (
        TestTypeConverterPyArrowFactory.yield_fixture_unpatched() as converter,
        pytest.raises(ValueError, match="Only one PyArrow annotation"),
    ):
        converter.convert_type_hint(
            Annotated[str, PtPyArrowStringField, PtPyArrowOtherStringField], config
        )


def test_invalid_nested_annotation_rejected_even_with_replacement() -> None:
    """Validate child annotations before applying a parent replacement."""
    config = TestPtFileConfigFactory.build_minimal()
    with (
        TestTypeConverterPyArrowFactory.yield_fixture_unpatched() as converter,
        pytest.raises(TypeError, match="requires a str field"),
    ):
        converter.convert_type_hint(list[Annotated[int, PtPyArrowStringField]], config)


@pytest.mark.parametrize(
    "type_hint",
    (
        NotRequired[Annotated[str | None, PtPyArrowOtherStringField]],
        Required[Annotated[str | None, PtPyArrowOtherStringField]],
    ),
)
def test_required_wrappers_preserve_union_replacement(
    type_hint: TypeForm[object],
) -> None:
    """Retain a nullable union replacement through TypedDict requiredness wrappers."""
    config = TestPtFileConfigFactory.build_minimal()
    with TestTypeConverterPyArrowFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(type_hint, config) == "pa.string()"


@pytest.mark.parametrize(
    ("type_hint", "expected"),
    (
        (
            list[Callable[..., object]],
            "pa.list_(pa.field('item', pa.null(), nullable=True))",
        ),
        (
            dict[str, object],
            "pa.map_(pa.string(), cast('Any', pa.field('value', pa.null(), nullable=True)))",
        ),
    ),
)
def test_opaque_null_collection_values(
    type_hint: TypeForm[object], expected: str
) -> None:
    """Arrow requires fields using its null-only type to be nullable."""
    config = TestPtFileConfigFactory.build_minimal()
    with TestTypeConverterPyArrowFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(type_hint, config) == expected


def test_opaque_null_mapping_key_rejected() -> None:
    """Reject nonnullable source types whose configured Arrow key type is null."""
    config = TestPtFileConfigFactory.build_minimal()
    with (
        TestTypeConverterPyArrowFactory.yield_fixture_unpatched() as converter,
        pytest.raises(ValueError, match="keys cannot use the null type"),
    ):
        converter.convert_type_hint(dict[object, int], config)


def test_type_alias_preserves_nullable_union() -> None:
    """Inspect alias union arms before base conversion discards None."""
    assert is_type_hint.is_nullable_type_hint(PyArrowNullableAlias)
    config = TestPtFileConfigFactory.build_minimal()
    with TestTypeConverterPyArrowFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(PyArrowNullableAlias, config) == "pa.int64()"


def test_nullable_enum() -> None:
    """An enum permitting None produces a nullable non-null value type."""
    assert is_type_hint.is_nullable_type_hint(PyArrowNullableEnum)
    config = TestPtFileConfigFactory.build_minimal()
    with TestTypeConverterPyArrowFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(PyArrowNullableEnum, config) == "pa.string()"


@pytest.mark.parametrize(
    "case",
    (*PT_SUPPORTED_TYPE_CASES, *PT_SUPPORTED_DATACLASS_TYPE_CASES),
    ids=lambda case: case.field_name,
)
def test_supported_expressions_construct_arrow_types(
    case: PtSupportedTypeCase, tmp_path: Path
) -> None:
    """Execute every supported expression against the actual PyArrow runtime."""
    pyarrow = importlib.import_module("pyarrow")
    config = TestPtFileConfigFactory.build_minimal()
    with TestTypeConverterPyArrowFactory.yield_fixture_unpatched() as converter:
        expression = converter.convert_type_hint(case.python_type, config)
    assert isinstance(_construct_pyarrow_type(expression, tmp_path), pyarrow.DataType)


@pytest.mark.parametrize("member_count", (128, 129))
def test_dense_union_member_limit(member_count: int, tmp_path: Path) -> None:
    """Accept all Arrow signed-byte type codes and reject overflow explicitly."""
    config = TestPtFileConfigFactory.build_minimal()
    type_hint = _build_pyarrow_binary_union(member_count)
    with TestTypeConverterPyArrowFactory.yield_fixture_unpatched() as converter:
        if member_count == 129:
            with pytest.raises(ValueError, match="at most 128 distinct member types"):
                converter.convert_type_hint(type_hint, config)
        else:
            expression = converter.convert_type_hint(type_hint, config)
            assert expression.count("pa.field(") == 128
            assert _construct_pyarrow_type(expression, tmp_path).num_fields == 128


@pytest.mark.parametrize(
    ("type_hint", "expected"),
    (
        (
            Annotated[str | None, PtPyArrowDictionaryField],
            "pa.dictionary(pa.int32(), pa.string())",
        ),
        (Literal[None], "pa.null()"),  # noqa: PYI061 - exercise a null-only Literal.
    ),
)
def test_annotated_nullable_and_null_only_types(
    type_hint: TypeForm[object], expected: str
) -> None:
    """Apply union modifiers and retain standalone null-only literal types."""
    config = TestPtFileConfigFactory.build_minimal()
    with TestTypeConverterPyArrowFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(type_hint, config) == expected


def test_aliased_annotation_validation() -> None:
    """Validate marker compatibility after resolving an explicit type alias."""
    config = TestPtFileConfigFactory.build_minimal()
    with (
        TestTypeConverterPyArrowFactory.yield_fixture_unpatched() as converter,
        pytest.raises(TypeError, match="requires a str field"),
    ):
        converter.convert_type_hint(PyArrowInvalidStringAlias, config)


def _build_pyarrow_binary_union(member_count: int) -> Any:
    """Build a union with distinct annotation replacements for every member."""
    member_hints = tuple(
        Annotated[
            bytes,
            type(
                f"SizedBinary{index}",
                (PtPyArrowSizedBinaryField,),
                {"binary_size": index},
            ),
        ]
        for index in range(member_count)
    )
    return reduce(or_, cast("Any", member_hints))


def _construct_pyarrow_type(expression: str, directory: Path) -> Any:
    """Import a generated expression as a standalone Python module."""
    schema_names = sorted(
        {
            node.id
            for node in ast.walk(ast.parse(expression, mode="eval"))
            if isinstance(node, ast.Name) and node.id.endswith("_PYARROW_SCHEMAS")
        }
    )
    schema_declarations = "".join(f"{name} = pa.schema(())\n" for name in schema_names)

    module_path = directory / "generated_arrow_type.py"
    module_path.write_text(
        "from typing import Any, cast\nimport pyarrow as pa\n"
        + schema_declarations
        + f"ARROW_TYPE = {expression}\n",
        encoding="utf-8",
    )

    spec = spec_from_file_location("generated_arrow_type", module_path)
    assert spec is not None
    assert spec.loader is not None

    module = module_from_spec(spec)
    spec.loader.exec_module(module)

    return module.ARROW_TYPE
