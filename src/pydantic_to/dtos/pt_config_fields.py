"""Field-traversal config namespace for pydantic_to."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import fields as dataclass_fields
from enum import Enum
from typing import Annotated, Any, Final, TypeAlias, cast

from pydantic import BaseModel, Field, WithJsonSchema

from pydantic_to.dtos.dtos_base import _FrozenPydanticModelBase
from typing_utils import is_dataclass_type

# Keep typing.TypeAlias (not PEP 695 `type`) for Python 3.10+ library support.
PtFieldSupplementFunc: TypeAlias = Callable[[str, object], Mapping[str, Any] | None]

_CALLABLE_OR_NULL_JSON_SCHEMA: Final[dict[str, object]] = {
    "anyOf": [
        {"type": "null"},
        {
            "type": "string",
            "description": (
                "Python callable; documented as a dotted name or short label."
            ),
        },
    ]
}


class PydanticToFieldsConfig(_FrozenPydanticModelBase):
    """Field-walk options nested under PydanticToFileConfig.fields_config."""

    field_supplement_func: Annotated[
        PtFieldSupplementFunc | None,
        Field(
            description=(
                "Optional function called for each field during file generation to add derived or computed fields. "
                "Applies to both schemas and constants files."
            ),
            examples=[
                'lambda field_name, type_hint: {f"{field_name}_str": {"type": "string"}}',
                'lambda field_name, type_hint: {f"{field_name}_str": {"type": "keyword"}}',
            ],
        ),
        WithJsonSchema(_CALLABLE_OR_NULL_JSON_SCHEMA),
    ] = None
    skip_dunder_vars: bool = Field(
        default=True,
        description=(
            "When True, omit attributes whose names are dunder-style "
            "(e.g. __name__) during model traversal."
        ),
    )
    skip_non_model_fields: bool = Field(
        default=True,
        description=(
            "When True, omit names that are not declared fields on the model: "
            "BaseModel.model_fields, dataclass fields(), or Enum __members__ "
            "(class attributes, methods, and other non-field members)."
        ),
    )
    skip_private_vars: bool = Field(
        default=True,
        description=(
            "When True, omit private attributes: names starting with '__' but not "
            "ending with '__' (e.g. __secret), and Python-mangled forms like "
            "_ClassName__secret."
        ),
    )
    skip_protected_vars: bool = Field(
        default=True,
        description=(
            "When True, omit protected attributes that start with a single '_' "
            "and are not private/dunder (e.g. _internal_id)."
        ),
    )

    def should_skip_field(
        self,
        field_name: str,
        model_or_enum_class: type[BaseModel] | type[Enum] | type[object],
    ) -> bool:
        """Return True when field_name should be omitted for this config."""
        if self.skip_non_model_fields:
            if isinstance(model_or_enum_class, type) and issubclass(
                model_or_enum_class, BaseModel
            ):
                if field_name not in model_or_enum_class.model_fields:
                    return True
            elif isinstance(model_or_enum_class, type) and issubclass(
                model_or_enum_class, Enum
            ):
                if field_name not in model_or_enum_class.__members__:
                    return True
            elif is_dataclass_type(model_or_enum_class):
                # cast: is_dataclass_type already narrowed; dataclasses.fields typing is strict.
                dataclass_field_names = {
                    field.name
                    for field in dataclass_fields(cast(Any, model_or_enum_class))
                }
                if field_name not in dataclass_field_names:
                    return True
            else:
                raise TypeError(
                    "Expected BaseModel, dataclass, or Enum class; "
                    f"got {model_or_enum_class!r}"
                )

        is_dunder = field_name.startswith("__") and field_name.endswith("__")
        if self.skip_dunder_vars and is_dunder:
            return True

        # "__attr" before mangling, or "_ClassName__attr" after Python name mangling.
        is_private = (
            field_name.startswith("__") and not field_name.endswith("__")
        ) or (
            field_name.startswith("_")
            and "__" in field_name[1:]
            and not field_name.endswith("__")
        )
        if self.skip_private_vars and is_private:
            return True

        is_protected = (
            field_name.startswith("_")
            and not field_name.startswith("__")
            and not is_private
        )

        return bool(self.skip_protected_vars and is_protected)
