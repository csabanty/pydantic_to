"""Tests for pydantic_to.pydantic_model_traverser.PydanticModelTraverser."""

from __future__ import annotations

import pytest

from pydantic_to.dtos.internal_dtos import PtType
from pydantic_to_fixtures.pt_supported_type_cases import (
    PT_SUPPORTED_DATACLASS_TYPE_CASES,
    PT_SUPPORTED_TYPE_CASES,
    PtSupportedTypeCase,
    PtSupportedTypesDataclass,
    pt_supported_types_model_for_case,
)
from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    PtExampleDataclass,
    PtExampleModel,
    PtNestedExampleDataclass,
    PtNestedExampleModel,
    PtSelfReferencingExampleDataclass,
    PtSelfReferencingExampleModel,
    PtTraversalDataclassOwnerExampleModel,
    PtTraversalExampleModel,
    TestPtTraversedFieldFactory,
    TestPydanticModelTraverserFactory,
    TestPydanticToFileConfigFactory,
)
from typing_utils import get_pydantic_model_type_hints
from typing_utils_fixtures.supported_type_cases import (
    SUPPORTED_DATACLASS_TYPE_CASES,
    SUPPORTED_TYPE_CASES,
)

_SUPPORTED_CASE_BY_FIELD_NAME = {case.field_name: case for case in SUPPORTED_TYPE_CASES}
_SUPPORTED_DATACLASS_CASE_BY_FIELD_NAME = {
    case.field_name: case for case in SUPPORTED_DATACLASS_TYPE_CASES
}


def test_iter_traversed_fields_flat() -> None:
    """iter_traversed_fields should yield leaf fields for a flat model."""
    config = TestPydanticToFileConfigFactory.build()
    type_hints_dict = get_pydantic_model_type_hints(PtExampleModel)

    with TestPydanticModelTraverserFactory.yield_fixture_unpatched() as traverser:
        assert tuple(traverser.iter_traversed_fields(config)) == (
            TestPtTraversedFieldFactory.build(
                field_name="value",
                field_path="value",
                model_name="PtExampleModel",
                pt_type=PtType.STR,
                type_hint=type_hints_dict["value"],
            ),
        )


def test_iter_traversed_fields_explicit_model_class() -> None:
    """iter_traversed_fields should walk only the provided model_class."""
    config = TestPydanticToFileConfigFactory.build_traversal_example()
    type_hints_dict = get_pydantic_model_type_hints(PtExampleModel)

    with TestPydanticModelTraverserFactory.yield_fixture_unpatched() as traverser:
        assert tuple(traverser.iter_traversed_fields(config, PtExampleModel)) == (
            TestPtTraversedFieldFactory.build(
                field_name="value",
                field_path="value",
                model_name="PtExampleModel",
                pt_type=PtType.STR,
                type_hint=type_hints_dict["value"],
            ),
        )


def test_iter_traversed_fields_invalid_model_entry() -> None:
    """iter_traversed_fields should reject non-BaseModel/dataclass/Enum model entries."""
    config = TestPydanticToFileConfigFactory.build_invalid_model_entry()

    with (
        TestPydanticModelTraverserFactory.yield_fixture_unpatched() as traverser,
        pytest.raises(
            TypeError,
            match=(
                r"Expected BaseModel, dataclass, or Enum in models; "
                r"got <class 'object'>"
            ),
        ),
    ):
        tuple(traverser.iter_traversed_fields(config))


def test_iter_traversed_fields_nested_optional_and_list() -> None:
    """iter_traversed_fields should yield nested refs and nested/list leaves."""
    config = TestPydanticToFileConfigFactory.build_traversal_example()
    root_type_hints_dict = get_pydantic_model_type_hints(PtTraversalExampleModel)
    nested_type_hints_dict = get_pydantic_model_type_hints(PtNestedExampleModel)

    with TestPydanticModelTraverserFactory.yield_fixture_unpatched() as traverser:
        assert tuple(traverser.iter_traversed_fields(config)) == (
            TestPtTraversedFieldFactory.build(
                field_name="count",
                field_path="count",
                model_name="PtTraversalExampleModel",
                optional=True,
                pt_type=PtType.INT,
                type_hint=root_type_hints_dict["count"],
            ),
            TestPtTraversedFieldFactory.build(
                field_name="nested",
                field_path="nested",
                model_name="PtTraversalExampleModel",
                nested_model_name="PtNestedExampleModel",
                pt_type=PtType.PYDANTIC_MODEL,
                type_hint=root_type_hints_dict["nested"],
            ),
            TestPtTraversedFieldFactory.build(
                field_name="flag",
                field_path="nested.flag",
                model_name="PtNestedExampleModel",
                pt_type=PtType.BOOL,
                type_hint=nested_type_hints_dict["flag"],
            ),
            TestPtTraversedFieldFactory.build(
                field_name="tags",
                field_path="tags",
                model_name="PtTraversalExampleModel",
                pt_type=PtType.LIST,
                type_hint=root_type_hints_dict["tags"],
            ),
            TestPtTraversedFieldFactory.build(
                field_name="value",
                field_path="value",
                model_name="PtTraversalExampleModel",
                pt_type=PtType.STR,
                type_hint=root_type_hints_dict["value"],
            ),
        )


def test_iter_traversed_fields_self_referencing_model() -> None:
    """iter_traversed_fields should stop expanding when a model is already seen."""
    config = TestPydanticToFileConfigFactory.build_self_referencing_example()
    type_hints_dict = get_pydantic_model_type_hints(PtSelfReferencingExampleModel)

    with TestPydanticModelTraverserFactory.yield_fixture_unpatched() as traverser:
        assert tuple(traverser.iter_traversed_fields(config)) == (
            TestPtTraversedFieldFactory.build(
                field_name="nested",
                field_path="nested",
                model_name="PtSelfReferencingExampleModel",
                nested_model_name="PtSelfReferencingExampleModel",
                optional=True,
                pt_type=PtType.PYDANTIC_MODEL,
                type_hint=type_hints_dict["nested"],
            ),
            TestPtTraversedFieldFactory.build(
                field_name="value",
                field_path="value",
                model_name="PtSelfReferencingExampleModel",
                pt_type=PtType.STR,
                type_hint=type_hints_dict["value"],
            ),
        )


def test_iter_traversed_fields_dataclass_root() -> None:
    """iter_traversed_fields should walk a dataclass root like a BaseModel."""
    config = TestPydanticToFileConfigFactory.build_dataclass_example()
    type_hints_dict = get_pydantic_model_type_hints(PtExampleDataclass)

    with TestPydanticModelTraverserFactory.yield_fixture_unpatched() as traverser:
        assert tuple(traverser.iter_traversed_fields(config)) == (
            TestPtTraversedFieldFactory.build(
                field_name="value",
                field_path="value",
                model_name="PtExampleDataclass",
                pt_type=PtType.STR,
                type_hint=type_hints_dict["value"],
            ),
        )


def test_iter_traversed_fields_nested_and_list_dataclass() -> None:
    """iter_traversed_fields should expand nested dataclass and list[dataclass]."""
    config = TestPydanticToFileConfigFactory.build_dataclass_owner_example()
    root_type_hints_dict = get_pydantic_model_type_hints(
        PtTraversalDataclassOwnerExampleModel
    )
    nested_type_hints_dict = get_pydantic_model_type_hints(PtNestedExampleDataclass)

    with TestPydanticModelTraverserFactory.yield_fixture_unpatched() as traverser:
        assert tuple(traverser.iter_traversed_fields(config)) == (
            TestPtTraversedFieldFactory.build(
                field_name="nested",
                field_path="nested",
                model_name="PtTraversalDataclassOwnerExampleModel",
                nested_model_name="PtNestedExampleDataclass",
                pt_type=PtType.DATACLASS,
                type_hint=root_type_hints_dict["nested"],
            ),
            TestPtTraversedFieldFactory.build(
                field_name="flag",
                field_path="nested.flag",
                model_name="PtNestedExampleDataclass",
                pt_type=PtType.BOOL,
                type_hint=nested_type_hints_dict["flag"],
            ),
            TestPtTraversedFieldFactory.build(
                field_name="nested_list",
                field_path="nested_list",
                model_name="PtTraversalDataclassOwnerExampleModel",
                nested_model_name="PtNestedExampleDataclass",
                pt_type=PtType.LIST,
                type_hint=root_type_hints_dict["nested_list"],
            ),
            TestPtTraversedFieldFactory.build(
                field_name="flag",
                field_path="nested_list.flag",
                model_name="PtNestedExampleDataclass",
                pt_type=PtType.BOOL,
                type_hint=nested_type_hints_dict["flag"],
            ),
            TestPtTraversedFieldFactory.build(
                field_name="value",
                field_path="value",
                model_name="PtTraversalDataclassOwnerExampleModel",
                pt_type=PtType.STR,
                type_hint=root_type_hints_dict["value"],
            ),
        )


def test_iter_traversed_fields_self_referencing_dataclass() -> None:
    """iter_traversed_fields should stop expanding when a dataclass is already seen."""
    config = TestPydanticToFileConfigFactory.build_self_referencing_dataclass_example()
    type_hints_dict = get_pydantic_model_type_hints(PtSelfReferencingExampleDataclass)

    with TestPydanticModelTraverserFactory.yield_fixture_unpatched() as traverser:
        assert tuple(traverser.iter_traversed_fields(config)) == (
            TestPtTraversedFieldFactory.build(
                field_name="nested",
                field_path="nested",
                model_name="PtSelfReferencingExampleDataclass",
                nested_model_name="PtSelfReferencingExampleDataclass",
                optional=True,
                pt_type=PtType.DATACLASS,
                type_hint=type_hints_dict["nested"],
            ),
            TestPtTraversedFieldFactory.build(
                field_name="value",
                field_path="value",
                model_name="PtSelfReferencingExampleDataclass",
                pt_type=PtType.STR,
                type_hint=type_hints_dict["value"],
            ),
        )


@pytest.mark.parametrize(
    "case",
    PT_SUPPORTED_TYPE_CASES,
    ids=[case.field_name for case in PT_SUPPORTED_TYPE_CASES],
)
def test_iter_traversed_fields_supported_registry(case: PtSupportedTypeCase) -> None:
    """iter_traversed_fields should yield each SupportedTypes* field with its PtType."""
    config = TestPydanticToFileConfigFactory.build_supported_types_example()
    owner_model = pt_supported_types_model_for_case(
        _SUPPORTED_CASE_BY_FIELD_NAME[case.field_name]
    )
    type_hints_dict = get_pydantic_model_type_hints(owner_model)

    with TestPydanticModelTraverserFactory.yield_fixture_unpatched() as traverser:
        traversed_fields = tuple(traverser.iter_traversed_fields(config))

    fields_by_name = {field.field_name: field for field in traversed_fields}

    nested_model_name: str | None = None
    if case.pt_type.is_expandable_object():
        assert isinstance(case.python_type, type)
        nested_model_name = case.python_type.__name__

    assert fields_by_name[case.field_name] == TestPtTraversedFieldFactory.build(
        field_name=case.field_name,
        field_path=case.field_name,
        model_name=owner_model.__name__,
        nested_model_name=nested_model_name,
        optional=_SUPPORTED_CASE_BY_FIELD_NAME[case.field_name].is_optional,
        pt_type=case.pt_type,
        type_hint=type_hints_dict[case.field_name],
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
    config = TestPydanticToFileConfigFactory.build_supported_dataclass_types_example()
    type_hints_dict = get_pydantic_model_type_hints(PtSupportedTypesDataclass)

    with TestPydanticModelTraverserFactory.yield_fixture_unpatched() as traverser:
        traversed_fields = tuple(traverser.iter_traversed_fields(config))

    fields_by_name = {field.field_name: field for field in traversed_fields}

    nested_model_name: str | None = None
    if case.pt_type.is_expandable_object():
        assert isinstance(case.python_type, type)
        nested_model_name = case.python_type.__name__

    assert fields_by_name[case.field_name] == TestPtTraversedFieldFactory.build(
        field_name=case.field_name,
        field_path=case.field_name,
        model_name="PtSupportedTypesDataclass",
        nested_model_name=nested_model_name,
        optional=_SUPPORTED_DATACLASS_CASE_BY_FIELD_NAME[case.field_name].is_optional,
        pt_type=case.pt_type,
        type_hint=type_hints_dict[case.field_name],
    )
