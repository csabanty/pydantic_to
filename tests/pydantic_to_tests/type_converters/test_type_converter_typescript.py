"""Tests for pydantic_to.type_converters.type_converter_typescript.TypeConverterTypescript."""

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
    PtElasticTextField,
    PtTypescriptDateField,
    PtTypescriptNumberField,
    PtTypescriptReadonlyField,
)
from pydantic_to_fixtures.fixture_pt_types import (
    PtCustomFraction,
    PtCustomOpaqueType,
    PtCustomTypescriptArrayAnnotation,
    PtCustomTypescriptReplacementAnnotation,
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
    TestPtFileConfigFactory,
    TestPtTypescriptConfigFactory,
    TestTypeConverterTypescriptFactory,
    yield_patch_base_type_converter_no_structured_models,
)


@pytest.mark.parametrize(
    ("type_hint", "expected"),
    [
        (Any, "unknown"),
        (PtCustomOpaqueType, "unknown"),
        (list[list[PtCustomOpaqueType]], "unknown[][]"),
        (AnyUrl, "string"),
        (Decimal, "string"),
        (Literal[1, 2] | int, "number"),  # noqa: PYI051 - intentional nonstandard Literal|int
        (Mapping[str, list[bool]], "Record<string, boolean[]>"),
        (PtNestedExampleDataclass, "PtNestedExampleDataclass"),
        (PtNestedExampleModel, "PtNestedExampleModel"),
        (SecretStr | str, "string"),
        (bool, "boolean"),
        (bool | int, "number"),
        (bool | int | float | None, "number"),
        (bytes | int, "string"),
        (date, "string"),
        (date | datetime, "string"),
        (datetime, "string"),
        (dict[str, int | float | None], "Record<string, number>"),
        (dict[str, int], "Record<string, number>"),
        (float, "number"),
        (int, "number"),
        (int | float | None, "number"),
        (int | str, "string"),
        (int | str | None, "string"),
        (list[PtNestedExampleDataclass], "PtNestedExampleDataclass[]"),
        (list[PtNestedExampleModel], "PtNestedExampleModel[]"),
        (list[int | None], "number[]"),
        (list[int | float | None], "number[]"),
        (list[int | str | None], "string[]"),
        (list[int] | list[str], "unknown"),
        (list[list[bool]], "boolean[][]"),
        (list[str], "string[]"),
        (str, "string"),
        (str | None, "string"),
        (str | int | None, "string"),
    ],
)
def test_convert_type_hint(type_hint: TypeForm[object], expected: str) -> None:
    """convert_type_hint should format lists, dicts, models, Any, and scalars for TS."""
    config = TestPtFileConfigFactory.build()

    with TestTypeConverterTypescriptFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(type_hint, config) == expected


@pytest.mark.parametrize(
    "case",
    PT_SUPPORTED_DATACLASS_TYPE_CASES,
    ids=[case.field_name for case in PT_SUPPORTED_DATACLASS_TYPE_CASES],
)
def test_convert_type_hint_supported_dataclass_registry(
    case: PtSupportedTypeCase,
) -> None:
    """convert_type_hint should emit each dataclass-registry typescript_type."""
    config = TestPtFileConfigFactory.build_supported_dataclass_types_example()

    with TestTypeConverterTypescriptFactory.yield_fixture_unpatched() as converter:
        assert (
            converter.convert_type_hint(case.python_type, config)
            == case.typescript_type
        )


@pytest.mark.parametrize(
    "case",
    PT_SUPPORTED_TYPE_CASES,
    ids=[case.field_name for case in PT_SUPPORTED_TYPE_CASES],
)
def test_convert_type_hint_supported_registry(case: PtSupportedTypeCase) -> None:
    """convert_type_hint should emit each registry typescript_type."""
    config = TestPtFileConfigFactory.build_supported_types_example()

    with TestTypeConverterTypescriptFactory.yield_fixture_unpatched() as converter:
        assert (
            converter.convert_type_hint(case.python_type, config)
            == case.typescript_type
        )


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
        ("decimal", Decimal),
        ("float", float),
        ("int", int),
        ("ip", IPv4Address),
        ("ip_range", IPv4Network),
        ("none", type(None)),
        ("string_secret", SecretStr),
        ("string", str),
        ("url", AnyUrl),
    ),
)
def test_convert_type_hint_configured_defaults(
    field_name: str, type_hint: TypeForm[object]
) -> None:
    """convert_type_hint should honor every configured TypeScript scalar default."""
    config = TestPtFileConfigFactory.build(
        typescript_config=TestPtTypescriptConfigFactory.build_minimal(
            **{f"default_{field_name}_type": "CustomValue"}
        ),
    )

    with TestTypeConverterTypescriptFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(type_hint, config) == "CustomValue"
        assert (
            converter.convert_type_hint(
                cast("TypeForm[object]", GenericAlias(list, type_hint)), config
            )
            == "CustomValue[]"
        )


@pytest.mark.parametrize(
    ("type_hint", "expected"),
    (
        (Annotated[date, PtTypescriptDateField], "Date"),
        (Annotated[datetime, PtTypescriptDateField], "Date"),
        (Annotated[Decimal, PtTypescriptNumberField], "number"),
        (Annotated[str, PtTypescriptReadonlyField], "Readonly<string>"),
        (Annotated[list[str], PtTypescriptReadonlyField], "Readonly<string[]>"),
        (list[Annotated[date, PtTypescriptDateField]], "Date[]"),
        (
            dict[str, Annotated[Decimal, PtTypescriptNumberField]],
            "Record<string, number>",
        ),
        (Annotated[date | None, PtTypescriptDateField], "Date"),
        (list[list[Annotated[date, PtTypescriptDateField] | None]], "Date[][]"),
        (
            Annotated[date, PtTypescriptDateField, PtTypescriptReadonlyField],
            "Readonly<Date>",
        ),
        (Annotated[str, PtElasticTextField], "string"),
        (Annotated[str, PtCustomTypescriptReplacementAnnotation], "CustomValue"),
        (
            Annotated[
                str,
                PtCustomTypescriptArrayAnnotation,
                PtTypescriptReadonlyField,
            ],
            "Readonly<Array<string>>",
        ),
        (
            Annotated[
                str,
                PtTypescriptReadonlyField,
                PtCustomTypescriptArrayAnnotation,
            ],
            "Array<Readonly<string>>",
        ),
    ),
)
def test_convert_type_hint_annotations(
    type_hint: TypeForm[object], expected: str
) -> None:
    """convert_type_hint should apply replacements and ordered modifiers at their annotated depth."""
    config = TestPtFileConfigFactory.build()

    with TestTypeConverterTypescriptFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(type_hint, config) == expected


def test_convert_type_hint_multiple_replacement_annotations_raises() -> None:
    """convert_type_hint should reject multiple TypeScript replacement annotations."""
    config = TestPtFileConfigFactory.build()
    hint = Annotated[
        date, PtTypescriptDateField, PtCustomTypescriptReplacementAnnotation
    ]

    with (
        TestTypeConverterTypescriptFactory.yield_fixture_unpatched() as converter,
        pytest.raises(
            ValueError, match="Only one TypeScript annotation can replace a field type"
        ),
    ):
        converter.convert_type_hint(hint, config)


@pytest.mark.parametrize(
    "type_hint",
    (
        Annotated[str, PtTypescriptDateField],
        list[Annotated[str, PtTypescriptDateField]],
        Annotated[
            dict[str, Annotated[str, PtTypescriptDateField]],
            PtCustomTypescriptReplacementAnnotation,
        ],
    ),
)
def test_convert_type_hint_annotation_python_type_mismatch(
    type_hint: TypeForm[object],
) -> None:
    """convert_type_hint should validate markers even below a replacement annotation."""
    config = TestPtFileConfigFactory.build()

    with (
        TestTypeConverterTypescriptFactory.yield_fixture_unpatched() as converter,
        pytest.raises(TypeError, match="PtTypescriptDateField requires a date field"),
    ):
        converter.convert_type_hint(type_hint, config)


@pytest.mark.parametrize("container", (list, set, frozenset))
@pytest.mark.parametrize(
    ("field_name", "type_hint", "typescript_type", "expected"),
    (
        (
            "callable",
            Callable[[int], str],
            "(value: number) => string",
            "((value: number) => string)[]",
        ),
        (
            "custom_object",
            PtCustomOpaqueType,
            "object & { id: string }",
            "(object & { id: string })[]",
        ),
        ("string", str, "string | number", "(string | number)[]"),
    ),
)
def test_convert_type_hint_configured_array_expression(
    container: type,
    field_name: str,
    type_hint: TypeForm[object],
    typescript_type: str,
    expected: str,
) -> None:
    """Array types should preserve function, intersection, and union expression precedence."""
    config = TestPtFileConfigFactory.build(
        typescript_config=TestPtTypescriptConfigFactory.build_minimal(
            **{f"default_{field_name}_type": typescript_type}
        ),
    )

    with TestTypeConverterTypescriptFactory.yield_fixture_unpatched() as converter:
        assert (
            converter.convert_type_hint(
                cast("TypeForm[object]", GenericAlias(container, type_hint)), config
            )
            == expected
        )


@pytest.mark.parametrize(
    "type_hint", (dict[str, int], Mapping[str, list[bool]], list[dict[str, int]])
)
def test_convert_type_hint_configured_dictionary(type_hint: TypeForm[object]) -> None:
    """Dictionary overrides should replace inferred Records at every collection depth."""
    config = TestPtFileConfigFactory.build(
        typescript_config=TestPtTypescriptConfigFactory.build_minimal(
            default_dict_type="ConfiguredDict"
        )
    )

    with TestTypeConverterTypescriptFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(type_hint, config) == (
            "ConfiguredDict[]"
            if type_hint == list[dict[str, int]]
            else "ConfiguredDict"
        )


def test_convert_type_hint_dictionary_annotation_overrides_config() -> None:
    """Dictionary annotations should replace the configured dictionary type before modifiers run."""
    config = TestPtFileConfigFactory.build(
        typescript_config=TestPtTypescriptConfigFactory.build_minimal(
            default_dict_type="ConfiguredDict"
        )
    )
    hint = Annotated[
        dict[str, int],
        PtCustomTypescriptReplacementAnnotation,
        PtTypescriptReadonlyField,
    ]

    with TestTypeConverterTypescriptFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(hint, config) == "Readonly<CustomValue>"


@pytest.mark.parametrize(
    "model", (PtNestedExampleModel, PtNestedExampleDataclass, PtOptionalTypedDict)
)
@pytest.mark.parametrize("container", (None, list, set))
def test_convert_type_hint_configured_pt_model(
    model: type, container: type | None
) -> None:
    """Structured overrides should cover models, dataclasses, and TypedDicts in collections."""
    config = TestPtFileConfigFactory.build(
        typescript_config=TestPtTypescriptConfigFactory.build_minimal(
            default_pt_model_type="ConfiguredModel"
        )
    )
    hint = cast(
        "TypeForm[object]",
        model if container is None else GenericAlias(container, model),
    )

    with TestTypeConverterTypescriptFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(hint, config) == (
            "ConfiguredModel" if container is None else "ConfiguredModel[]"
        )


def test_convert_type_hint_configured_pt_model_union() -> None:
    """Structured unions should use one configured replacement and preserve annotation precedence."""
    config = TestPtFileConfigFactory.build(
        typescript_config=TestPtTypescriptConfigFactory.build_minimal(
            default_pt_model_type="ConfiguredModel"
        )
    )

    with TestTypeConverterTypescriptFactory.yield_fixture_unpatched() as converter:
        assert (
            converter.convert_type_hint(
                PtNestedExampleModel | PtNestedExampleDataclass, config
            )
            == "ConfiguredModel"
        )
        assert (
            converter.convert_type_hint(
                Annotated[
                    PtNestedExampleModel, PtCustomTypescriptReplacementAnnotation
                ],
                config,
            )
            == "CustomValue"
        )


def test_convert_type_hint_configured_dictionary_validates_child_annotations() -> None:
    """Dictionary config overrides should still reject invalid markers on their values."""
    config = TestPtFileConfigFactory.build(
        typescript_config=TestPtTypescriptConfigFactory.build_minimal(
            default_dict_type="ConfiguredDict"
        )
    )
    hint = dict[str, Annotated[str, PtTypescriptDateField]]

    with (
        TestTypeConverterTypescriptFactory.yield_fixture_unpatched() as converter,
        pytest.raises(TypeError, match="PtTypescriptDateField requires a date field"),
    ):
        converter.convert_type_hint(hint, config)


@pytest.mark.parametrize("default_type", (None, "ConfiguredModel"))
def test_convert_type_hint_configured_pt_model_dispatch_fallback(
    default_type: str | None,
) -> None:
    """Direct structured dispatch should honor the same configured override as model discovery."""
    config = TestPtFileConfigFactory.build(
        typescript_config=TestPtTypescriptConfigFactory.build_minimal(
            default_pt_model_type=default_type
        )
    )

    with (
        TestTypeConverterTypescriptFactory.yield_fixture_unpatched() as converter,
        yield_patch_base_type_converter_no_structured_models(),
    ):
        assert converter.convert_type_hint(PtNestedExampleModel, config) == (
            "PtNestedExampleModel" if default_type is None else "ConfiguredModel"
        )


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
        typescript_config=TestPtTypescriptConfigFactory.build_minimal(
            default_decimal_type="DecimalValue", default_fraction_type="FractionValue"
        )
    )

    with TestTypeConverterTypescriptFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(Decimal, config) == "DecimalValue"
        assert converter.convert_type_hint(fraction_type, config) == "FractionValue"


@pytest.mark.parametrize(
    ("overrides", "expected_decimal", "expected_fraction"),
    (
        ({"default_decimal_type": "DecimalValue"}, "DecimalValue", "string"),
        ({"default_fraction_type": "FractionValue"}, "string", "FractionValue"),
    ),
)
def test_convert_type_hint_fraction_default_does_not_share_decimal_override(
    overrides: dict[str, str], expected_decimal: str, expected_fraction: str
) -> None:
    """Changing either numeric type should preserve the other type's independent default."""
    config = TestPtFileConfigFactory.build(
        typescript_config=TestPtTypescriptConfigFactory.build_minimal(**overrides)
    )

    with TestTypeConverterTypescriptFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(Decimal, config) == expected_decimal
        assert converter.convert_type_hint(Fraction, config) == expected_fraction


@pytest.mark.parametrize(
    "model", (PtNestedExampleModel, PtNestedExampleDataclass, PtOptionalTypedDict)
)
@pytest.mark.parametrize("container", (list, set, frozenset))
@pytest.mark.parametrize("collection_type", ("Array", "ReadonlyArray"))
def test_convert_type_hint_configured_model_collection_type(
    model: type, container: type, collection_type: str
) -> None:
    """Structured collection settings should cover models, dataclasses, and TypedDicts across collection types."""
    config = TestPtFileConfigFactory.build(
        typescript_config=TestPtTypescriptConfigFactory.build_minimal(
            default_pt_model_collection_type=collection_type
        )
    )
    hint = cast("TypeForm[object]", GenericAlias(container, model))

    with TestTypeConverterTypescriptFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(hint, config) == (
            f"{model.__name__}[]"
            if collection_type == "Array"
            else f"ReadonlyArray<{model.__name__}>"
        )


@pytest.mark.parametrize(
    ("type_hint", "expected"),
    (
        (list[PtNestedExampleModel | None], "ReadonlyArray<PtNestedExampleModel>"),
        (list[PtNestedExampleModel] | None, "ReadonlyArray<PtNestedExampleModel>"),
        (
            list[PtNestedExampleModel | PtNestedExampleDataclass],
            "ReadonlyArray<PtNestedExampleModel | PtNestedExampleDataclass>",
        ),
        (
            list[list[PtNestedExampleModel]],
            "ReadonlyArray<ReadonlyArray<PtNestedExampleModel>>",
        ),
        (
            set[frozenset[PtNestedExampleModel]],
            "ReadonlyArray<ReadonlyArray<PtNestedExampleModel>>",
        ),
        (
            list[
                Annotated[PtNestedExampleModel, PtCustomTypescriptReplacementAnnotation]
            ],
            "ReadonlyArray<CustomValue>",
        ),
        (
            list[Annotated[PtNestedExampleModel, PtTypescriptReadonlyField]],
            "ReadonlyArray<Readonly<PtNestedExampleModel>>",
        ),
        (
            Annotated[list[PtNestedExampleModel], PtTypescriptReadonlyField],
            "Readonly<ReadonlyArray<PtNestedExampleModel>>",
        ),
        (
            Annotated[
                list[PtNestedExampleModel], PtCustomTypescriptReplacementAnnotation
            ],
            "CustomValue",
        ),
        (list[int], "number[]"),
        (set[str], "string[]"),
        (frozenset[bool], "boolean[]"),
        (list[dict[str, int]], "Record<string, number>[]"),
        (list[list[int]], "number[][]"),
        (list[PtCustomOpaqueType], "unknown[]"),
    ),
)
def test_convert_type_hint_readonly_model_collections(
    type_hint: TypeForm[object], expected: str
) -> None:
    """Readonly model arrays should preserve annotation depth, unions, and scalar array defaults."""
    config = TestPtFileConfigFactory.build(
        typescript_config=TestPtTypescriptConfigFactory.build_minimal(
            default_pt_model_collection_type="ReadonlyArray"
        )
    )

    with TestTypeConverterTypescriptFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(type_hint, config) == expected


@pytest.mark.parametrize("container", (list, set, frozenset))
@pytest.mark.parametrize(
    ("collection_type", "element_type", "expected"),
    (
        ("Array", "ConfiguredModel", "ConfiguredModel[]"),
        ("Array", "First | Second", "(First | Second)[]"),
        ("Array", "object & { id: string }", "(object & { id: string })[]"),
        ("Array", "(value: number) => string", "((value: number) => string)[]"),
        ("ReadonlyArray", "ConfiguredModel", "ReadonlyArray<ConfiguredModel>"),
        ("ReadonlyArray", "First | Second", "ReadonlyArray<First | Second>"),
        (
            "ReadonlyArray",
            "object & { id: string }",
            "ReadonlyArray<object & { id: string }>",
        ),
        (
            "ReadonlyArray",
            "(value: number) => string",
            "ReadonlyArray<(value: number) => string>",
        ),
    ),
)
def test_convert_type_hint_configured_model_collection_element_type(
    container: type, collection_type: str, element_type: str, expected: str
) -> None:
    """Configured structured element expressions should preserve precedence in either collection format."""
    config = TestPtFileConfigFactory.build(
        typescript_config=TestPtTypescriptConfigFactory.build_minimal(
            default_pt_model_collection_type=collection_type,
            default_pt_model_type=element_type,
        )
    )
    hint = cast("TypeForm[object]", GenericAlias(container, PtNestedExampleModel))

    with TestTypeConverterTypescriptFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(hint, config) == expected
