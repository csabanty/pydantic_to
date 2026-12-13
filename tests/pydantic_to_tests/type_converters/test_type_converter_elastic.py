"""Tests for pydantic_to.type_converters.type_converter_elastic.TypeConverterElastic."""

from __future__ import annotations

import sys
from collections.abc import Callable, Mapping
from datetime import date, datetime
from decimal import Decimal
from fractions import Fraction
from ipaddress import IPv4Address, IPv4Network
from types import GenericAlias
from typing import Annotated, Any, Literal, cast

import pytest
from pydantic import AnyUrl, SecretStr

if sys.version_info >= (3, 15):
    from typing import TypeForm
else:
    from typing_extensions import TypeForm

from pydantic_to.pt_custom_annotations import (
    PtElasticDisableDocValuesField,
    PtElasticFlattenedDictField,
    PtElasticNestedField,
    PtElasticObjectField,
    PtElasticSkipIndexingField,
    PtElasticTextField,
)
from pydantic_to_fixtures.fixture_pt_types import (
    PtCustomElasticMapAnnotation,
    PtCustomFraction,
    PtCustomOpaqueType,
    PtNestedExampleDataclass,
    PtNestedExampleModel,
    PtOptionalTypedDict,
)
from pydantic_to_fixtures.pt_supported_type_cases import (
    PT_SUPPORTED_DATACLASS_TYPE_CASES,
    PT_SUPPORTED_TYPE_CASES,
    PtSupportedTypeCase,
)
from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    TestPtElasticConfigFactory,
    TestPtFileConfigFactory,
    TestTypeConverterElasticFactory,
)

_TEXT_WITH_KEYWORD: dict[str, Any] = {
    "type": "text",
    "fields": {"keyword": {"ignore_above": 256, "type": "keyword"}},
}


@pytest.mark.parametrize(
    ("annotation", "expected"),
    (
        (PtElasticFlattenedDictField, {"type": "flattened", "index": False}),
        (PtElasticNestedField, {"type": "nested", "index": False}),
        (PtElasticObjectField, {"type": "object", "index": False}),
    ),
)
def test_convert_type_hint_nested_collection_metadata(
    annotation: type, expected: dict[str, Any]
) -> None:
    """Preserve mapping and modifier metadata inside optional nested collection elements."""
    config = TestPtFileConfigFactory.build()
    hint = list[
        list[Annotated[dict[str, int], annotation, PtElasticSkipIndexingField] | None]
    ]
    with TestTypeConverterElasticFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(hint, config) == expected


def test_convert_type_hint_nested_unmarked_dict() -> None:
    """Unmarked dictionaries remain unsupported at every collection depth."""
    config = TestPtFileConfigFactory.build()
    with (
        TestTypeConverterElasticFactory.yield_fixture_unpatched() as converter,
        pytest.raises(ValueError, match="PtElasticFlattenedDictField"),
    ):
        converter.convert_type_hint(list[list[dict[str, int]]], config)


def test_convert_type_hint_mapping_override_validates_elements() -> None:
    """A replacement mapping cannot hide an invalid marker on a child value."""
    config = TestPtFileConfigFactory.build()
    hint = Annotated[
        dict[str, Annotated[int, PtElasticTextField]],
        PtElasticFlattenedDictField,
    ]

    with (
        TestTypeConverterElasticFactory.yield_fixture_unpatched() as converter,
        pytest.raises(TypeError, match="PtElasticTextField requires a str field"),
    ):
        converter.convert_type_hint(hint, config)


@pytest.mark.parametrize(
    "type_hint",
    (
        list[Annotated[PtNestedExampleModel, PtElasticTextField]],
        list[list[Annotated[PtNestedExampleDataclass, PtElasticTextField]]],
    ),
)
def test_convert_type_hint_nested_collection_rejects_incompatible_element_metadata(
    type_hint: TypeForm[object],
) -> None:
    """Structured collection elements still validate annotations before choosing an Elasticsearch nested mapping."""
    config = TestPtFileConfigFactory.build()
    with (
        TestTypeConverterElasticFactory.yield_fixture_unpatched() as converter,
        pytest.raises(TypeError, match="PtElasticTextField requires a str field"),
    ):
        converter.convert_type_hint(type_hint, config)


@pytest.mark.parametrize(
    ("type_hint", "expected"),
    [
        (PtCustomOpaqueType, {"type": "object", "enabled": False}),
        (list[list[PtCustomOpaqueType]], {"type": "object", "enabled": False}),
        (
            Annotated[Mapping[str, float], PtElasticFlattenedDictField],
            {"type": "flattened"},
        ),
        (
            Annotated[Mapping[str, float], PtElasticNestedField],
            {"type": "nested"},
        ),
        (
            Annotated[Mapping[str, float], PtElasticObjectField],
            {"type": "object"},
        ),
        (
            Annotated[Mapping[str, str], PtCustomElasticMapAnnotation],
            {"dynamic": "strict", "type": "object"},
        ),
        (
            Annotated[
                str,
                PtElasticTextField,
                PtElasticSkipIndexingField,
            ],
            {"type": "text", "index": False},
        ),
        (
            Annotated[
                str,
                PtElasticSkipIndexingField,
                PtElasticDisableDocValuesField,
            ],
            {
                "type": "text",
                "fields": {
                    "keyword": {
                        "ignore_above": 256,
                        "type": "keyword",
                        "doc_values": False,
                    }
                },
                "index": False,
            },
        ),
        (
            Annotated[str, PtElasticTextField],
            {"type": "text"},
        ),
        (
            Annotated[str, PtElasticSkipIndexingField],
            {**_TEXT_WITH_KEYWORD, "index": False},
        ),
        (
            Annotated[int, PtElasticDisableDocValuesField],
            {"type": "long", "doc_values": False},
        ),
        (
            Annotated[str, PtElasticDisableDocValuesField],
            {
                "type": "text",
                "fields": {
                    "keyword": {
                        "ignore_above": 256,
                        "type": "keyword",
                        "doc_values": False,
                    }
                },
            },
        ),
        (Any, {"type": "object", "enabled": False}),
        (Decimal, {"type": "keyword"}),
        (Literal[1, 2] | int, {"type": "long"}),  # noqa: PYI051 - intentional nonstandard Literal|int
        (PtNestedExampleDataclass, {"type": "object", "properties": {}}),
        (PtNestedExampleModel, {"type": "object", "properties": {}}),
        (SecretStr | str, {"doc_values": False, "index": False, "type": "keyword"}),
        (bool, {"type": "boolean"}),
        (bool | int, {"type": "long"}),
        (bool | int | float | None, {"type": "double"}),
        (bytes | int, _TEXT_WITH_KEYWORD),
        (date | datetime, {"type": "date"}),
        (float, {"type": "double"}),
        (int, {"type": "long"}),
        (int | float | None, {"type": "double"}),
        (int | str, _TEXT_WITH_KEYWORD),
        (int | str | None, _TEXT_WITH_KEYWORD),
        (list[PtNestedExampleDataclass], {"type": "nested", "properties": {}}),
        (list[PtNestedExampleModel], {"type": "nested", "properties": {}}),
        (list[int | float | None], {"type": "double"}),
        (list[int | str | None], _TEXT_WITH_KEYWORD),
        (list[int], {"type": "long"}),
        (list[int] | list[str], {"type": "object", "enabled": False}),
        (list[str], _TEXT_WITH_KEYWORD),
        (str, _TEXT_WITH_KEYWORD),
        (str | int | None, _TEXT_WITH_KEYWORD),
    ],
)
def test_convert_type_hint(
    type_hint: TypeForm[object], expected: dict[str, Any]
) -> None:
    """convert_type_hint should apply markers and map scalars, Any, and lists."""
    config = TestPtFileConfigFactory.build()

    with TestTypeConverterElasticFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(type_hint, config) == expected


def test_convert_type_hint_annotation_python_type_mismatch() -> None:
    """convert_type_hint should reject annotations applied to incompatible fields."""
    config = TestPtFileConfigFactory.build()

    with (
        TestTypeConverterElasticFactory.yield_fixture_unpatched() as converter,
        pytest.raises(
            TypeError,
            match=(
                r"PtElasticFlattenedDictField requires a Mapping field, "
                r"got type_hint=<class 'int'>"
            ),
        ),
    ):
        converter.convert_type_hint(Annotated[int, PtElasticFlattenedDictField], config)


@pytest.mark.parametrize(
    ("type_hint", "expected"),
    [
        (Decimal, dict(TestPtElasticConfigFactory.CUSTOM_OVERRIDE_DECIMAL_MAPPING)),
        (Fraction, {"type": "keyword"}),
        (float, dict(TestPtElasticConfigFactory.CUSTOM_OVERRIDE_FLOAT_MAPPING)),
        (str, dict(TestPtElasticConfigFactory.CUSTOM_OVERRIDE_STRING_MAPPING)),
    ],
)
def test_convert_type_hint_configured_defaults(
    type_hint: TypeForm[object], expected: dict[str, Any]
) -> None:
    """convert_type_hint should honor configured scalar mapping defaults."""
    config = TestPtFileConfigFactory.build(
        elastic_config=TestPtElasticConfigFactory.build_with_custom_overrides(),
    )

    with TestTypeConverterElasticFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(type_hint, config) == expected


def test_convert_type_hint_list_of_model() -> None:
    """convert_type_hint should map list[Model] as nested with an empty properties bag."""
    config = TestPtFileConfigFactory.build_traversal_example()

    with TestTypeConverterElasticFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(list[PtNestedExampleModel], config) == {
            "type": "nested",
            "properties": {},
        }


def test_convert_type_hint_nested_model() -> None:
    """convert_type_hint should return an object shell with an empty properties bag."""
    config = TestPtFileConfigFactory.build_traversal_example()

    with TestTypeConverterElasticFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(PtNestedExampleModel, config) == {
            "type": "object",
            "properties": {},
        }


@pytest.mark.parametrize(
    "case",
    PT_SUPPORTED_DATACLASS_TYPE_CASES,
    ids=[case.field_name for case in PT_SUPPORTED_DATACLASS_TYPE_CASES],
)
def test_convert_type_hint_supported_dataclass_registry(
    case: PtSupportedTypeCase,
) -> None:
    """convert_type_hint should emit each dataclass-registry elastic_mapping."""
    config = TestPtFileConfigFactory.build_supported_dataclass_types_example()

    with TestTypeConverterElasticFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(case.python_type, config) == dict(
            case.elastic_mapping
        )


@pytest.mark.parametrize(
    "case",
    PT_SUPPORTED_TYPE_CASES,
    ids=[case.field_name for case in PT_SUPPORTED_TYPE_CASES],
)
def test_convert_type_hint_supported_registry(case: PtSupportedTypeCase) -> None:
    """convert_type_hint should emit each registry elastic_mapping."""
    config = TestPtFileConfigFactory.build_supported_types_example()

    with TestTypeConverterElasticFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(case.python_type, config) == dict(
            case.elastic_mapping
        )


def test_convert_type_hint_multiple_replacement_annotations_raises() -> None:
    """convert_type_hint should reject multiple Elasticsearch replacement annotations."""
    config = TestPtFileConfigFactory.build()
    type_hint = Annotated[
        dict[str, float],
        PtElasticFlattenedDictField,
        PtElasticNestedField,
    ]

    with (
        TestTypeConverterElasticFactory.yield_fixture_unpatched() as converter,
        pytest.raises(
            ValueError,
            match=(
                r"Only one Elasticsearch annotation can replace a field mapping; "
                r"got annotations=\('PtElasticFlattenedDictField', "
                r"'PtElasticNestedField'\)"
            ),
        ),
    ):
        converter.convert_type_hint(type_hint, config)


def test_convert_type_hint_unmarked_dict() -> None:
    """convert_type_hint should reject unmarked dict/Mapping fields."""
    config = TestPtFileConfigFactory.build()

    with (
        TestTypeConverterElasticFactory.yield_fixture_unpatched() as converter,
        pytest.raises(
            ValueError,
            match=(
                r"type_hint=dict\[str, float\].*"
                r"PtElasticFlattenedDictField"
            ),
        ),
    ):
        converter.convert_type_hint(dict[str, float], config)


@pytest.mark.parametrize(
    ("field_name", "type_hint"),
    (
        ("any", Any),
        ("bool", bool),
        ("bytes", bytes),
        ("callable", Callable[[int], str]),
        ("complex", complex),
        ("custom_object", PtCustomOpaqueType),
        ("date", date),
        ("datetime", datetime),
        ("int", int),
        ("ip", IPv4Address),
        ("ip_range", IPv4Network),
        ("none", type(None)),
        ("string_secret", SecretStr),
        ("url", AnyUrl),
    ),
)
def test_convert_type_hint_expanded_configured_defaults(
    field_name: str, type_hint: TypeForm[object]
) -> None:
    """convert_type_hint should honor every expanded scalar mapping default."""
    config = TestPtFileConfigFactory.build(
        elastic_config=TestPtElasticConfigFactory.build_minimal(
            **{
                f"default_{field_name}_mapping": {
                    "type": "keyword",
                    "ignore_above": 128,
                }
            }
        ),
    )

    with TestTypeConverterElasticFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(type_hint, config) == {
            "type": "keyword",
            "ignore_above": 128,
        }
        assert converter.convert_type_hint(
            cast("TypeForm[object]", GenericAlias(list, type_hint)), config
        ) == {
            "type": "keyword",
            "ignore_above": 128,
        }


@pytest.mark.parametrize(
    "type_hint", (dict[str, int], Mapping[str, list[bool]], list[dict[str, int]])
)
def test_convert_type_hint_configured_dictionary(type_hint: TypeForm[object]) -> None:
    """Dictionary overrides should enable unmarked dictionaries at every collection depth."""
    config = TestPtFileConfigFactory.build(
        elastic_config=TestPtElasticConfigFactory.build_minimal(
            default_dict_mapping={"type": "flattened"}
        )
    )

    with TestTypeConverterElasticFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(type_hint, config) == {"type": "flattened"}
        assert converter.convert_type_hint(
            Annotated[dict[str, int], PtElasticNestedField], config
        ) == {"type": "nested"}


@pytest.mark.parametrize(
    "model", (PtNestedExampleModel, PtNestedExampleDataclass, PtOptionalTypedDict)
)
@pytest.mark.parametrize("container", (None, list, set))
@pytest.mark.parametrize(
    ("mapping", "single_expected", "collection_expected"),
    (
        (
            {"type": "object"},
            {"type": "object", "properties": {}},
            {"type": "nested", "properties": {}},
        ),
        (
            {"type": "nested", "dynamic": "strict"},
            {"type": "nested", "dynamic": "strict", "properties": {}},
            {"type": "nested", "dynamic": "strict", "properties": {}},
        ),
        ({"type": "flattened"}, {"type": "flattened"}, {"type": "flattened"}),
        (
            {"type": "object", "enabled": False},
            {"type": "object", "enabled": False},
            {"type": "object", "enabled": False},
        ),
        (
            {"type": "object", "properties": {"extra": {"type": "keyword"}}},
            {"type": "object", "properties": {"extra": {"type": "keyword"}}},
            {"type": "nested", "properties": {"extra": {"type": "keyword"}}},
        ),
    ),
)
def test_convert_type_hint_configured_pt_model(
    model: type,
    container: type | None,
    mapping: dict[str, Any],
    single_expected: dict[str, Any],
    collection_expected: dict[str, Any],
) -> None:
    """Structured mapping defaults should preserve mapping options and collection semantics."""
    config = TestPtFileConfigFactory.build(
        elastic_config=TestPtElasticConfigFactory.build_minimal(
            default_pt_model_mapping=mapping
        )
    )
    hint = cast(
        "TypeForm[object]",
        model if container is None else GenericAlias(container, model),
    )

    with TestTypeConverterElasticFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(hint, config) == (
            single_expected if container is None else collection_expected
        )
        assert config.elastic_config.default_pt_model_mapping == mapping


def test_convert_type_hint_configured_pt_model_union() -> None:
    """Structured unions should use the configured model mapping without duplicating it."""
    config = TestPtFileConfigFactory.build(
        elastic_config=TestPtElasticConfigFactory.build_minimal(
            default_pt_model_mapping={"type": "flattened"}
        )
    )

    with TestTypeConverterElasticFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(
            PtNestedExampleModel | PtNestedExampleDataclass, config
        ) == {"type": "flattened"}


def test_convert_type_hint_configured_dictionary_validates_child_annotations() -> None:
    """Dictionary config overrides should still reject invalid markers on their values."""
    config = TestPtFileConfigFactory.build(
        elastic_config=TestPtElasticConfigFactory.build_minimal(
            default_dict_mapping={"type": "flattened"}
        )
    )
    hint = dict[str, Annotated[int, PtElasticTextField]]

    with (
        TestTypeConverterElasticFactory.yield_fixture_unpatched() as converter,
        pytest.raises(TypeError, match="PtElasticTextField requires a str field"),
    ):
        converter.convert_type_hint(hint, config)


@pytest.mark.parametrize(
    "fraction_type",
    (
        Fraction,
        PtCustomFraction,
        Fraction | None,
        Annotated[PtCustomFraction | None, "metadata"],
    ),
)
def test_convert_type_hint_independent_fraction_defaults(
    fraction_type: TypeForm[object],
) -> None:
    """Fraction overrides should stay independent of Decimal overrides across subclasses and wrappers."""
    config = TestPtFileConfigFactory.build(
        elastic_config=TestPtElasticConfigFactory.build_minimal(
            default_decimal_mapping={"scaling_factor": 100.0, "type": "scaled_float"},
            default_fraction_mapping={"scaling_factor": 1000.0, "type": "scaled_float"},
        )
    )

    with TestTypeConverterElasticFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(Decimal, config) == {
            "scaling_factor": 100.0,
            "type": "scaled_float",
        }
        assert converter.convert_type_hint(fraction_type, config) == {
            "scaling_factor": 1000.0,
            "type": "scaled_float",
        }


@pytest.mark.parametrize(
    "model", (PtNestedExampleModel, PtNestedExampleDataclass, PtOptionalTypedDict)
)
@pytest.mark.parametrize("container", (list, set, frozenset))
@pytest.mark.parametrize("collection_type", ("nested", "object"))
@pytest.mark.parametrize(
    "mapping",
    (
        {"type": "object"},
        {"type": "nested"},
        {"type": "flattened"},
        {"type": "object", "enabled": False},
    ),
)
def test_convert_type_hint_configured_model_collection_type(
    model: type, container: type, collection_type: str, mapping: dict[str, Any]
) -> None:
    """Collection settings should replace enabled object mappings while preserving explicit terminal shapes."""
    config = TestPtFileConfigFactory.build(
        elastic_config=TestPtElasticConfigFactory.build_minimal(
            default_pt_model_mapping=mapping,
            default_pt_model_collection_type=collection_type,
        )
    )
    hint = cast("TypeForm[object]", GenericAlias(container, model))
    expected = dict(mapping)
    if mapping["type"] in ("object", "nested") and mapping.get("enabled") is not False:
        expected["properties"] = {}
        if mapping["type"] == "object":
            expected["type"] = collection_type

    with TestTypeConverterElasticFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(hint, config) == expected


@pytest.mark.parametrize(
    "type_hint",
    (
        Annotated[str, PtElasticTextField, PtElasticDisableDocValuesField],
        Annotated[dict[str, int], PtElasticObjectField, PtElasticDisableDocValuesField],
        Annotated[dict[str, int], PtElasticNestedField, PtElasticDisableDocValuesField],
    ),
)
def test_convert_type_hint_disable_doc_values_on_unsupported_type_raises(
    type_hint: TypeForm[object],
) -> None:
    """DisableDocValuesField should raise ValueError when stacked onto an unsupported Elasticsearch field type."""
    config = TestPtFileConfigFactory.build()

    with (
        TestTypeConverterElasticFactory.yield_fixture_unpatched() as converter,
        pytest.raises(
            ValueError,
            match=r"PtElasticDisableDocValuesField cannot disable doc_values on Elasticsearch field type",
        ),
    ):
        converter.convert_type_hint(type_hint, config)
