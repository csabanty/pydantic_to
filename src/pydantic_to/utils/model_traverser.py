"""Traverse Pydantic models, dataclasses, and TypedDicts into field paths and PtType values."""

from __future__ import annotations

import sys
from collections.abc import Iterator, Mapping
from typing import Annotated, Any, cast, get_args, get_origin

from typing_extensions import NotRequired, Required

if sys.version_info >= (
    3,
    15,
):  # pragma: no cover - Python version guard; avoid skewing coverage across versions
    from typing import TypeForm
else:  # pragma: no cover - Python version guard; avoid skewing coverage across versions
    from typing_extensions import TypeForm

from typing_slop import (
    get_python_type,
    get_type_hint,
    is_python_type,
    is_type_hint,
    types,
)

from pydantic_to.dtos.internal_dtos import PtTraversedField, PtType
from pydantic_to.pt_config.pt_config import PtFileConfig


class PtModelTraverser:
    """Walk Pydantic model, dataclass, and TypedDict fields with their paths and schema types."""

    def iter_traversed_fields(
        self,
        config: PtFileConfig,
        path_prefix: str = "",
    ) -> Iterator[PtTraversedField]:
        """Yield traversed fields for every non-Enum model in config.models.

        Walks Pydantic models, dataclasses, and TypedDicts recursively (parents before children),
        sorting fields A-Z at each level. Enum entries in config.models are skipped.

        Examples:
            Given:
                config.models = (StatusEnum, User)

                User(
                    address: Address(city: str),
                    name: str,
                    status: StatusEnum
                ):

            - StatusEnum is skipped as a top-level entry
            - PtTraversedField(field_name='address', field_path='address', nested_model_name='Address', ...)
            - PtTraversedField(field_name='city', field_path='address.city', nested_model_name=None, ...)
            - PtTraversedField(field_name='name', field_path='name', nested_model_name=None, ...)
            - PtTraversedField(field_name='status', field_path='status', nested_model_name=None, pt_type=PtType.ENUM, ...)

        Args:
            config: File configuration providing models and field skip rules.
            path_prefix: Dotted prefix prepended to each yielded field_path, e.g. 'address.'.

        Returns:
            Traversed fields in deterministic order, parents before children.

        Raises:
            TypeError: If a traversed class is not a BaseModel, dataclass, or TypedDict.
        """
        for model_class_entry in config.models:
            # Enums have no fields to traverse, so skip them here. They are allowed in config.models
            # so constants generators can generate constants for them.
            if is_python_type.is_enum_type(model_class_entry):
                continue

            yield from self._iter_traversed_fields(
                config,
                model_class_entry,
                model_class_entry.__name__,
                path_prefix,
                frozenset(),
            )

    def _build_field_path(self, path_prefix: str, field_name: str) -> str:
        """Build a dotted field path from path_prefix and field_name."""
        return f"{path_prefix}{field_name}"

    def _iter_traversed_fields(
        self,
        config: PtFileConfig,
        model_class: types.TypingSlopModel,
        root_model_name: str,
        path_prefix: str,
        seen_models: frozenset[types.TypingSlopModel],
    ) -> Iterator[PtTraversedField]:
        """Recursively yield fields for model_class under path_prefix, stopping on cycles.

        For each non-skipped field (optionally sorted A-Z), yields the field itself first,
        then recurses into any nested structured models with 'field_path.' as the new prefix.
        """
        # Stop recursing on self-referential or cyclic models, e.g. Node.parent: Node | None.
        if model_class in seen_models:
            return

        next_seen_models = seen_models.union({model_class})

        # e.g. {'address': Address, 'name': str, 'tags': list[str]}
        field_type_hints_dict = get_type_hint.get_model_field_type_hints(model_class)
        optional_field_names = _get_optional_model_field_names(
            model_class, field_type_hints_dict
        )
        for field_name in self._candidate_field_names(
            config, model_class, field_type_hints_dict
        ):
            type_hint = field_type_hints_dict[field_name]
            # e.g. path_prefix='address.' + field_name='city' -> 'address.city'
            field_path = self._build_field_path(path_prefix, field_name)
            # Extract nested structured models from the hint, e.g. Address -> (Address,), list[Address] -> (Address,), str -> ().
            structured_models = get_python_type.get_collection_model_types(type_hint)

            yield PtTraversedField(
                field_name=field_name,
                field_path=field_path,
                model_name=model_class.__name__,
                nested_model_name=structured_models[0].__name__
                if len(structured_models) == 1
                else None,
                optional=field_name in optional_field_names,
                pt_type=PtType.from_python_type(type_hint),
                root_model_name=root_model_name,
                type_hint=type_hint,
            )
            for nested_model in structured_models:
                yield from self._iter_traversed_fields(
                    config,
                    nested_model,
                    root_model_name,
                    f"{field_path}.",
                    next_seen_models,
                )

    def _candidate_field_names(
        self,
        config: PtFileConfig,
        model_class: types.TypingSlopModel,
        field_type_hints_dict: Mapping[str, TypeForm[object]],
    ) -> tuple[str, ...]:
        """Return field names in the configured order after applying skip rules."""
        field_names = tuple(
            field_name
            for field_name in field_type_hints_dict
            if not config.fields_config.should_skip_field(field_name, model_class)
        )
        return (
            tuple(sorted(field_names)) if config.style_config.sort_keys else field_names
        )


def _get_optional_model_field_names(
    model_class: types.TypingSlopModel,
    field_hints: Mapping[str, TypeForm[object]],
) -> frozenset[str]:
    """Return the field names on model_class that should be treated as optional.

    For Pydantic models and dataclasses, a field is optional if its type allows None
    (e.g. age: int | None -> optional, age: int = 0 -> not optional).

    For TypedDicts, a field is optional if the key itself can be omitted from the dict
    (e.g. NotRequired[str] or total=False -> optional, Required[str | None] -> not optional).
    """
    if not is_python_type.is_typed_dict_type(model_class):
        # e.g. {'name': str, 'age': int | None} -> frozenset({'age'})
        return frozenset(
            name
            for name, hint in field_hints.items()
            if is_type_hint.is_optional_type_hint(hint)
        )

    optional_names: set[str] = set()
    for name, hint in field_hints.items():
        # Unwrap Annotated layers so we can inspect Required/NotRequired,
        # e.g. Annotated[NotRequired[str], 'meta'] -> NotRequired[str].
        current_hint = hint
        while get_origin(current_hint) is Annotated:
            current_hint = get_args(current_hint)[0]

        origin = get_origin(current_hint)
        # Required[str | None] needs a key; NotRequired[str] does not.
        # Explicit wrappers correct key sets built from postponed string annotations.
        if origin is NotRequired or (
            origin is not Required
            and name in cast("Any", model_class).__optional_keys__
        ):
            optional_names.add(name)

    return frozenset(optional_names)
