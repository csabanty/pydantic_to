"""Traverse Pydantic models into field paths and PtType values."""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from enum import Enum
from typing import Any, TypeAlias, cast

from pydantic import BaseModel

from pydantic_to.dtos.internal_dtos import PtTraversedField, PtType
from pydantic_to.dtos.pt_config import PydanticToFileConfig
from typing_utils import (
    get_list_element_expandable_model_type,
    get_pydantic_model_type_hints,
    get_type_from_type_hint,
    is_dataclass_type,
    is_optional_type_hint,
    is_pydantic_model_type,
)

# BaseModel or dataclass class walked as a nested/root structured object.
# Keep typing.TypeAlias (not PEP 695 `type`) for Python 3.10+ library support.
PtExpandableModel: TypeAlias = type[BaseModel] | type[object]


class PydanticModelTraverser:
    """Walk Pydantic models and dataclasses and yield fields with normalized PtType values."""

    def iter_traversed_fields(
        self,
        config: PydanticToFileConfig,
        model_class: PtExpandableModel | None = None,
        path_prefix: str = "",
    ) -> Iterator[PtTraversedField]:
        """Yield fields under model_class, including nested model/list-of-model refs.

        Enum entries in config.models are skipped (constants-only).
        """
        if model_class is not None:
            yield from self._iter_traversed_fields(
                config,
                model_class,
                path_prefix,
                frozenset(),
            )
            return

        for model_class_entry in config.models:
            if isinstance(model_class_entry, type) and issubclass(
                model_class_entry, Enum
            ):
                continue
            if not isinstance(model_class_entry, type) or (
                not issubclass(model_class_entry, BaseModel)
                and not is_dataclass_type(model_class_entry)
            ):
                raise TypeError(
                    "Expected BaseModel, dataclass, or Enum in models; "
                    f"got {model_class_entry!r}"
                )

            yield from self._iter_traversed_fields(
                config,
                model_class_entry,
                path_prefix,
                frozenset(),
            )

    def _build_field_path(self, path_prefix: str, field_name: str) -> str:
        """Build a dotted field path from path_prefix and field_name."""
        return f"{path_prefix}{field_name}"

    def _iter_list_model_fields(
        self,
        config: PydanticToFileConfig,
        model_class: PtExpandableModel,
        field_name: str,
        field_path: str,
        type_hint: object,
        optional: bool,
        nested_model: PtExpandableModel,
        seen_models: frozenset[PtExpandableModel],
    ) -> Iterator[PtTraversedField]:
        """Yield the list field and nested fields for list[BaseModel|dataclass]."""
        yield PtTraversedField(
            field_name=field_name,
            field_path=field_path,
            model_name=model_class.__name__,
            nested_model_name=nested_model.__name__,
            optional=optional,
            pt_type=PtType.LIST,
            type_hint=type_hint,
        )
        yield from self._iter_traversed_fields(
            config,
            nested_model,
            f"{field_path}.",
            seen_models,
        )

    def _iter_nested_model_fields(
        self,
        config: PydanticToFileConfig,
        model_class: PtExpandableModel,
        field_name: str,
        field_path: str,
        type_hint: object,
        optional: bool,
        nested_model: PtExpandableModel,
        seen_models: frozenset[PtExpandableModel],
    ) -> Iterator[PtTraversedField]:
        """Yield the nested field and nested fields for a BaseModel/dataclass annotation."""
        yield PtTraversedField(
            field_name=field_name,
            field_path=field_path,
            model_name=model_class.__name__,
            nested_model_name=nested_model.__name__,
            optional=optional,
            pt_type=PtType.from_python_type(nested_model),
            type_hint=type_hint,
        )
        yield from self._iter_traversed_fields(
            config,
            nested_model,
            f"{field_path}.",
            seen_models,
        )

    def _iter_traversed_fields(
        self,
        config: PydanticToFileConfig,
        model_class: PtExpandableModel,
        path_prefix: str,
        seen_models: frozenset[PtExpandableModel],
    ) -> Iterator[PtTraversedField]:
        """Yield traversed fields for model_class under path_prefix."""
        if model_class in seen_models:
            return

        next_seen_models = seen_models | {model_class}
        type_hints_dict = get_pydantic_model_type_hints(model_class)

        for field_name in self._sorted_candidate_field_names(
            config, model_class, type_hints_dict
        ):
            type_hint = type_hints_dict[field_name]
            field_path = self._build_field_path(path_prefix, field_name)
            python_type = get_type_from_type_hint(type_hint)
            optional = is_optional_type_hint(type_hint)

            if is_pydantic_model_type(python_type) or is_dataclass_type(python_type):
                yield from self._iter_nested_model_fields(
                    config,
                    model_class,
                    field_name,
                    field_path,
                    type_hint,
                    optional,
                    cast(PtExpandableModel, python_type),
                    next_seen_models,
                )
                continue

            list_element_model = get_list_element_expandable_model_type(python_type)
            if list_element_model is not None:
                yield from self._iter_list_model_fields(
                    config,
                    model_class,
                    field_name,
                    field_path,
                    type_hint,
                    optional,
                    list_element_model,
                    next_seen_models,
                )
                continue

            yield PtTraversedField(
                field_name=field_name,
                field_path=field_path,
                model_name=model_class.__name__,
                nested_model_name=None,
                optional=optional,
                pt_type=PtType.from_python_type(python_type),
                type_hint=type_hint,
            )

    def _sorted_candidate_field_names(
        self,
        config: PydanticToFileConfig,
        model_class: PtExpandableModel,
        type_hints_dict: Mapping[str, Any],
    ) -> tuple[str, ...]:
        """Return sorted field names after applying config skip rules."""
        return tuple(
            sorted(
                field_name
                for field_name in type_hints_dict
                if not config.fields_config.should_skip_field(field_name, model_class)
            )
        )
