"""Field-traversal config namespace for pydantic_to."""

from __future__ import annotations

import sys
from collections.abc import Callable, Mapping
from dataclasses import fields as dataclass_fields
from enum import Enum
from typing import Annotated, Any, Final, TypeAlias, cast

from pydantic import BaseModel, Field, GetPydanticSchema, WithJsonSchema
from typing_slop import get_type_hint, is_python_type, types

from pydantic_to.dtos.dtos_base import _FrozenPydanticModelBase

if sys.version_info >= (
    3,
    15,
):  # pragma: no cover - Python version guard; avoid skewing coverage across versions
    from typing import TypeForm
else:  # pragma: no cover - Python version guard; avoid skewing coverage across versions
    from typing_extensions import TypeForm


class PtFieldSupplementInput(_FrozenPydanticModelBase):
    """Input context for `PtFieldsConfig.field_supplement_func`."""

    field_name: str = Field(
        description="Declared name of the field being supplemented, without parent path segments.",
        examples=["revenue", "username", "market_cap"],
    )
    type_hint: Annotated[
        TypeForm[object],
        GetPydanticSchema(lambda _source_type, handler: handler(object)),
    ] = Field(
        description="Resolved Python annotation for the field, including optional or container types when declared.",
        examples=["float", "Decimal | None", "list[str]"],
    )


# Keep typing.TypeAlias (not PEP 695 `type`) for Python 3.10+ library support.
PtFieldSupplementFunc: TypeAlias = Callable[
    [PtFieldSupplementInput], Mapping[str, Any] | None
]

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


class PtFieldsConfig(_FrozenPydanticModelBase):
    """Field-walk options nested under PtFileConfig.fields_config."""

    field_supplement_func: Annotated[
        PtFieldSupplementFunc | None,
        Field(
            description=(
                "Optional function called for each field during file generation to add derived or computed fields. "
                "Applies to both schemas and constants files."
            ),
            examples=[
                'lambda context: {f"{context.field_name}_str": {"type": "string"}}',
                'lambda context: {f"{context.field_name}_str": {"type": "keyword"}}',
            ],
        ),
        WithJsonSchema(_CALLABLE_OR_NULL_JSON_SCHEMA),
    ] = None
    skip_dunder_vars: bool = Field(
        default=True,
        description=(
            "When True, omit attributes whose names are dunder-style "
            "(e.g. __name__) during Pydantic model, dataclass, or TypedDict traversal."
        ),
    )
    skip_non_model_fields: bool = Field(
        default=True,
        description=(
            "When True, omit names that are not declared fields on the Pydantic model, dataclass, or TypedDict: "
            "BaseModel.model_fields and model_computed_fields, dataclass fields(), TypedDict keys, or Enum __members__ "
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
        model_or_enum_class: types.TypingSlopModel | type[Enum],
    ) -> bool:
        """Return True when field_name should be omitted for this config.

        Args:
            field_name: Attribute or field name being inspected during traversal.
            model_or_enum_class: Pydantic BaseModel, dataclass, TypedDict, or Enum class owning the field.

        Returns:
            True when field_name should be skipped; otherwise False.

        Raises:
            TypeError: If skip_non_model_fields is True and model_or_enum_class is not a BaseModel, dataclass, TypedDict, or Enum class.

        Examples:
            >>> from pydantic import BaseModel
            >>> from pydantic_to.pt_config import PtFieldsConfig

            >>> class User(BaseModel):
            ...     name: str

            >>> config = PtFieldsConfig()
            >>> config.should_skip_field("name", User)
            False

            >>> config.should_skip_field("_internal", User)
            True

            >>> config.should_skip_field("not_a_field", User)
            True
        """
        if self.skip_non_model_fields and field_name not in _get_model_field_names(
            model_or_enum_class
        ):
            return True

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


def _get_model_field_names(
    model_or_enum_class: types.TypingSlopModel | type[Enum],
) -> frozenset[str]:
    """Get declared field names, e.g. a dataclass with name: str -> frozenset({"name"}).

    Raises TypeError for classes other than Pydantic models, dataclasses, TypedDicts, or enums.
    """
    if is_python_type.is_pydantic_model_type(model_or_enum_class):
        model_class = cast("type[BaseModel]", model_or_enum_class)
        return frozenset(model_class.model_fields).union(
            model_class.model_computed_fields
        )

    if is_python_type.is_dataclass_type(model_or_enum_class):
        return frozenset(
            field.name for field in dataclass_fields(cast("Any", model_or_enum_class))
        )

    if is_python_type.is_typed_dict_type(model_or_enum_class):
        return frozenset(get_type_hint.get_model_field_type_hints(model_or_enum_class))

    if is_python_type.is_enum_type(model_or_enum_class):
        return frozenset(cast("type[Enum]", model_or_enum_class).__members__)

    raise TypeError(
        "Expected BaseModel, dataclass, TypedDict, or Enum class; "
        f"got {model_or_enum_class!r}"
    )
