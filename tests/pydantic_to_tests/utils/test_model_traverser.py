"""Tests for pydantic_to.utils.model_traverser.PtModelTraverser."""

from __future__ import annotations

import sys

import pytest

if sys.version_info >= (3, 15):
    from typing import TypeForm
else:
    from typing_extensions import TypeForm

from typing_slop import get_type_hint

from pydantic_to.dtos.internal_dtos import PtType
from pydantic_to_fixtures import (
    SUPPORTED_DATACLASS_TYPE_CASES,
    SUPPORTED_TYPE_CASES,
    AdvancedComputedModel,
    AdvancedSelfModel,
    SupportedExampleTypedDict,
    SupportedExampleTypedDictOptional,
    SupportedInheritedTypedDict,
    SupportedStructuredDataclass,
)
from pydantic_to_fixtures.fixture_pt_types import (
    PtExampleDataclass,
    PtExampleModel,
    PtNestedExampleDataclass,
    PtNestedExampleModel,
    PtSelfReferencingExampleDataclass,
    PtSelfReferencingExampleModel,
    PtTraversalDataclassOwnerExampleModel,
    PtTraversalExampleModel,
)
from pydantic_to_fixtures.pt_supported_type_cases import (
    PT_SUPPORTED_DATACLASS_TYPE_CASES,
    PT_SUPPORTED_TYPE_CASES,
    PtSupportedTypeCase,
    PtSupportedTypesDataclass,
    PtSupportedTypesTypedDict,
    pt_supported_types_model_for_case,
)
from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    TestPtFileConfigFactory,
    TestPtModelTraverserFactory,
    TestPtTraversedFieldFactory,
)

_SUPPORTED_CASE_BY_FIELD_NAME = {case.field_name: case for case in SUPPORTED_TYPE_CASES}
_SUPPORTED_DATACLASS_CASE_BY_FIELD_NAME = {
    case.field_name: case for case in SUPPORTED_DATACLASS_TYPE_CASES
}


def test_iter_traversed_fields_computed() -> None:
    """Computed fields traverse by Python name alongside the model's stored fields."""
    config = TestPtFileConfigFactory.build(models=(AdvancedComputedModel,))

    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        fields = tuple(traverser.iter_traversed_fields(config))

    expected_fields: tuple[tuple[str, PtType, TypeForm[object]], ...] = (
        ("cached_name", PtType.STR, str),
        ("first", PtType.STR, str),
        ("full_name", PtType.STR, str),
        ("has_name", PtType.BOOL, bool),
        ("last", PtType.STR, str),
        ("name_length", PtType.INT, int),
        ("name_lengths", PtType.LIST, list[int]),
        ("short_name_length", PtType.INT, int | None),
    )
    assert fields == tuple(
        TestPtTraversedFieldFactory.build_minimal(
            field_name=field_name,
            field_path=field_name,
            model_name="AdvancedComputedModel",
            optional=field_name == "short_name_length",
            pt_type=pt_type,
            type_hint=type_hint,
        )
        for field_name, pt_type, type_hint in expected_fields
    )


def test_iter_traversed_fields_dataclass_root() -> None:
    """iter_traversed_fields should walk a dataclass root like a BaseModel."""
    config = TestPtFileConfigFactory.build_dataclass_example()
    field_type_hints_dict = get_type_hint.get_model_field_type_hints(PtExampleDataclass)

    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        assert tuple(traverser.iter_traversed_fields(config)) == (
            TestPtTraversedFieldFactory.build_minimal(
                field_name="value",
                field_path="value",
                model_name="PtExampleDataclass",
                pt_type=PtType.STR,
                type_hint=field_type_hints_dict["value"],
            ),
        )


def test_iter_traversed_fields_flat() -> None:
    """iter_traversed_fields should yield leaf fields for a flat model."""
    config = TestPtFileConfigFactory.build()
    field_type_hints_dict = get_type_hint.get_model_field_type_hints(PtExampleModel)

    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        assert tuple(traverser.iter_traversed_fields(config)) == (
            TestPtTraversedFieldFactory.build_minimal(
                field_name="value",
                field_path="value",
                model_name="PtExampleModel",
                pt_type=PtType.STR,
                type_hint=field_type_hints_dict["value"],
            ),
        )


def test_iter_traversed_fields_invalid_model_entry() -> None:
    """iter_traversed_fields should reject entries that cannot declare structured fields."""
    config = TestPtFileConfigFactory.build_invalid_model_entry()

    with (
        TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser,
        pytest.raises(
            TypeError,
            match=(
                r"Expected a Pydantic model, dataclass, or TypedDict class, "
                r"got <class 'object'>\."
            ),
        ),
    ):
        tuple(traverser.iter_traversed_fields(config))


def test_iter_traversed_fields_nested_and_list_dataclass() -> None:
    """iter_traversed_fields should expand nested dataclass and list[dataclass]."""
    config = TestPtFileConfigFactory.build_dataclass_owner_example()
    root_field_type_hints_dict = get_type_hint.get_model_field_type_hints(
        PtTraversalDataclassOwnerExampleModel
    )
    nested_field_type_hints_dict = get_type_hint.get_model_field_type_hints(
        PtNestedExampleDataclass
    )

    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        assert tuple(traverser.iter_traversed_fields(config)) == (
            TestPtTraversedFieldFactory.build_minimal(
                field_name="nested",
                field_path="nested",
                model_name="PtTraversalDataclassOwnerExampleModel",
                nested_model_name="PtNestedExampleDataclass",
                pt_type=PtType.DATACLASS,
                type_hint=root_field_type_hints_dict["nested"],
            ),
            TestPtTraversedFieldFactory.build_minimal(
                field_name="flag",
                field_path="nested.flag",
                model_name="PtNestedExampleDataclass",
                pt_type=PtType.BOOL,
                root_model_name="PtTraversalDataclassOwnerExampleModel",
                type_hint=nested_field_type_hints_dict["flag"],
            ),
            TestPtTraversedFieldFactory.build_minimal(
                field_name="nested_list",
                field_path="nested_list",
                model_name="PtTraversalDataclassOwnerExampleModel",
                nested_model_name="PtNestedExampleDataclass",
                pt_type=PtType.LIST,
                type_hint=root_field_type_hints_dict["nested_list"],
            ),
            TestPtTraversedFieldFactory.build_minimal(
                field_name="flag",
                field_path="nested_list.flag",
                model_name="PtNestedExampleDataclass",
                pt_type=PtType.BOOL,
                root_model_name="PtTraversalDataclassOwnerExampleModel",
                type_hint=nested_field_type_hints_dict["flag"],
            ),
            TestPtTraversedFieldFactory.build_minimal(
                field_name="value",
                field_path="value",
                model_name="PtTraversalDataclassOwnerExampleModel",
                pt_type=PtType.STR,
                type_hint=root_field_type_hints_dict["value"],
            ),
        )


def test_iter_traversed_fields_nested_optional_and_list() -> None:
    """iter_traversed_fields should yield nested refs and nested/list leaves."""
    config = TestPtFileConfigFactory.build_traversal_example()
    root_field_type_hints_dict = get_type_hint.get_model_field_type_hints(
        PtTraversalExampleModel
    )
    nested_field_type_hints_dict = get_type_hint.get_model_field_type_hints(
        PtNestedExampleModel
    )

    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        assert tuple(traverser.iter_traversed_fields(config)) == (
            TestPtTraversedFieldFactory.build_minimal(
                field_name="count",
                field_path="count",
                model_name="PtTraversalExampleModel",
                optional=True,
                pt_type=PtType.INT,
                type_hint=root_field_type_hints_dict["count"],
            ),
            TestPtTraversedFieldFactory.build_minimal(
                field_name="nested",
                field_path="nested",
                model_name="PtTraversalExampleModel",
                nested_model_name="PtNestedExampleModel",
                pt_type=PtType.PYDANTIC_MODEL,
                type_hint=root_field_type_hints_dict["nested"],
            ),
            TestPtTraversedFieldFactory.build_minimal(
                field_name="flag",
                field_path="nested.flag",
                model_name="PtNestedExampleModel",
                pt_type=PtType.BOOL,
                root_model_name="PtTraversalExampleModel",
                type_hint=nested_field_type_hints_dict["flag"],
            ),
            TestPtTraversedFieldFactory.build_minimal(
                field_name="tags",
                field_path="tags",
                model_name="PtTraversalExampleModel",
                pt_type=PtType.LIST,
                type_hint=root_field_type_hints_dict["tags"],
            ),
            TestPtTraversedFieldFactory.build_minimal(
                field_name="value",
                field_path="value",
                model_name="PtTraversalExampleModel",
                pt_type=PtType.STR,
                type_hint=root_field_type_hints_dict["value"],
            ),
        )


@pytest.mark.parametrize(
    ("model_class", "expected"),
    (
        (SupportedExampleTypedDict, {"x": False, "y": False}),
        (
            SupportedExampleTypedDictOptional,
            {"age": True, "inherited_optional": True, "name": False},
        ),
        (
            SupportedInheritedTypedDict,
            {
                "age": True,
                "annotated_optional": True,
                "annotated_required": False,
                "inherited_optional": True,
                "name": False,
                "nullable": False,
            },
        ),
        (
            SupportedStructuredDataclass,
            {"defaulted": False, "nullable": True, "required": False},
        ),
    ),
)
def test_iter_traversed_fields_optional_key_presence(
    model_class: type, expected: dict[str, bool]
) -> None:
    """TypedDict keys use requiredness; dataclass fields use nullability regardless of defaults."""
    config = TestPtFileConfigFactory.build(models=(model_class,))

    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        fields = tuple(traverser.iter_traversed_fields(config))

    assert {field.field_name: field.optional for field in fields} == expected
    assert tuple(field.field_name for field in fields) == tuple(sorted(expected))


def test_iter_traversed_fields_self() -> None:
    """Self fields retain concrete model names and terminate recursive expansion."""
    config = TestPtFileConfigFactory.build(models=(AdvancedSelfModel,))
    field_hints = get_type_hint.get_model_field_type_hints(AdvancedSelfModel)

    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        fields = tuple(traverser.iter_traversed_fields(config))

    assert fields == tuple(
        TestPtTraversedFieldFactory.build_minimal(
            field_name=field_name,
            field_path=field_name,
            model_name="AdvancedSelfModel",
            nested_model_name=(
                "AdvancedSelfModel" if field_name not in {"lookup", "value"} else None
            ),
            optional=optional,
            pt_type=pt_type,
            type_hint=field_hints[field_name],
        )
        for field_name, optional, pt_type in (
            ("annotated_parent", True, PtType.PYDANTIC_MODEL),
            ("children", False, PtType.LIST),
            ("computed_parent", True, PtType.PYDANTIC_MODEL),
            ("legacy_children", False, PtType.LIST),
            ("lookup", False, PtType.DICT),
            ("parent", True, PtType.PYDANTIC_MODEL),
            ("value", False, PtType.INT),
        )
    )


def test_iter_traversed_fields_self_referencing_dataclass() -> None:
    """iter_traversed_fields should stop expanding when a dataclass is already seen."""
    config = TestPtFileConfigFactory.build_self_referencing_dataclass_example()
    field_type_hints_dict = get_type_hint.get_model_field_type_hints(
        PtSelfReferencingExampleDataclass
    )

    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        assert tuple(traverser.iter_traversed_fields(config)) == (
            TestPtTraversedFieldFactory.build_minimal(
                field_name="nested",
                field_path="nested",
                model_name="PtSelfReferencingExampleDataclass",
                nested_model_name="PtSelfReferencingExampleDataclass",
                optional=True,
                pt_type=PtType.DATACLASS,
                type_hint=field_type_hints_dict["nested"],
            ),
            TestPtTraversedFieldFactory.build_minimal(
                field_name="value",
                field_path="value",
                model_name="PtSelfReferencingExampleDataclass",
                pt_type=PtType.STR,
                type_hint=field_type_hints_dict["value"],
            ),
        )


def test_iter_traversed_fields_self_referencing_model() -> None:
    """iter_traversed_fields should stop expanding when a model is already seen."""
    config = TestPtFileConfigFactory.build_self_referencing_example()
    field_type_hints_dict = get_type_hint.get_model_field_type_hints(
        PtSelfReferencingExampleModel
    )

    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        assert tuple(traverser.iter_traversed_fields(config)) == (
            TestPtTraversedFieldFactory.build_minimal(
                field_name="nested",
                field_path="nested",
                model_name="PtSelfReferencingExampleModel",
                nested_model_name="PtSelfReferencingExampleModel",
                optional=True,
                pt_type=PtType.PYDANTIC_MODEL,
                type_hint=field_type_hints_dict["nested"],
            ),
            TestPtTraversedFieldFactory.build_minimal(
                field_name="value",
                field_path="value",
                model_name="PtSelfReferencingExampleModel",
                pt_type=PtType.STR,
                type_hint=field_type_hints_dict["value"],
            ),
        )


@pytest.mark.parametrize(
    "case",
    PT_SUPPORTED_DATACLASS_TYPE_CASES,
    ids=[case.field_name for case in PT_SUPPORTED_DATACLASS_TYPE_CASES],
)
def test_iter_traversed_fields_supported_dataclass_registry(
    case: PtSupportedTypeCase,
) -> None:
    """iter_traversed_fields should yield each SupportedTypesDataclass field with its PtType."""
    config = TestPtFileConfigFactory.build_supported_dataclass_types_example()
    field_type_hints_dict = get_type_hint.get_model_field_type_hints(
        PtSupportedTypesDataclass
    )

    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        traversed_fields = tuple(traverser.iter_traversed_fields(config))

    fields_by_name = {field.field_name: field for field in traversed_fields}

    nested_model_name: str | None = None
    if case.pt_type.is_expandable_object():
        assert isinstance(case.python_type, type)
        nested_model_name = case.python_type.__name__

    assert fields_by_name[case.field_name] == TestPtTraversedFieldFactory.build_minimal(
        field_name=case.field_name,
        field_path=case.field_name,
        model_name="PtSupportedTypesDataclass",
        nested_model_name=nested_model_name,
        optional=_SUPPORTED_DATACLASS_CASE_BY_FIELD_NAME[case.field_name].is_optional,
        pt_type=case.pt_type,
        type_hint=field_type_hints_dict[case.field_name],
    )


@pytest.mark.parametrize(
    "case",
    PT_SUPPORTED_DATACLASS_TYPE_CASES,
    ids=[case.field_name for case in PT_SUPPORTED_DATACLASS_TYPE_CASES],
)
def test_iter_traversed_fields_supported_typed_dict_registry(
    case: PtSupportedTypeCase,
) -> None:
    """iter_traversed_fields should yield each SupportedTypesTypedDict key with its PtType."""
    config = TestPtFileConfigFactory.build_supported_typed_dict_types_example()
    field_type_hints_dict = get_type_hint.get_model_field_type_hints(
        PtSupportedTypesTypedDict
    )

    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        traversed_fields = tuple(traverser.iter_traversed_fields(config))

    fields_by_name = {field.field_name: field for field in traversed_fields}

    nested_model_name: str | None = None
    if case.pt_type.is_expandable_object():
        assert isinstance(case.python_type, type)
        nested_model_name = case.python_type.__name__

    assert fields_by_name[case.field_name] == TestPtTraversedFieldFactory.build_minimal(
        field_name=case.field_name,
        field_path=case.field_name,
        model_name="PtSupportedTypesTypedDict",
        nested_model_name=nested_model_name,
        optional=_SUPPORTED_DATACLASS_CASE_BY_FIELD_NAME[case.field_name].is_optional,
        pt_type=case.pt_type,
        type_hint=field_type_hints_dict[case.field_name],
    )


@pytest.mark.parametrize(
    "case",
    PT_SUPPORTED_TYPE_CASES,
    ids=[case.field_name for case in PT_SUPPORTED_TYPE_CASES],
)
def test_iter_traversed_fields_supported_registry(case: PtSupportedTypeCase) -> None:
    """iter_traversed_fields should yield each SupportedTypes* field with its PtType."""
    config = TestPtFileConfigFactory.build_supported_types_example()
    owner_model = pt_supported_types_model_for_case(
        _SUPPORTED_CASE_BY_FIELD_NAME[case.field_name]
    )
    field_type_hints_dict = get_type_hint.get_model_field_type_hints(owner_model)

    with TestPtModelTraverserFactory.yield_fixture_unpatched() as traverser:
        traversed_fields = tuple(traverser.iter_traversed_fields(config))

    fields_by_name = {field.field_name: field for field in traversed_fields}

    nested_model_name: str | None = None
    if case.field_name in {"typed_dict_annotated", "typed_dict_list"}:
        nested_model_name = "SupportedExampleTypedDict"
    elif case.pt_type.is_expandable_object():
        assert isinstance(case.python_type, type)
        nested_model_name = case.python_type.__name__

    # Resolving postponed annotations creates distinct FieldInfo metadata instances.
    assert repr(fields_by_name[case.field_name].type_hint) == repr(
        field_type_hints_dict[case.field_name]
    )
    assert fields_by_name[case.field_name] == TestPtTraversedFieldFactory.build_minimal(
        field_name=case.field_name,
        field_path=case.field_name,
        model_name=owner_model.__name__,
        nested_model_name=nested_model_name,
        optional=_SUPPORTED_CASE_BY_FIELD_NAME[case.field_name].is_optional,
        pt_type=case.pt_type,
        type_hint=(
            fields_by_name[case.field_name].type_hint
            if case.field_name == "discriminated_union"
            else field_type_hints_dict[case.field_name]
        ),
    )
