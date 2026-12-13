"""Generic demo DTOs demonstrating all built-in and custom pydantic_to type annotations."""

from __future__ import annotations

import sys
from collections.abc import Mapping
from datetime import date
from decimal import Decimal
from typing import Annotated, Any

from pydantic import BaseModel, ConfigDict

if sys.version_info >= (
    3,
    15,
):  # pragma: no cover - Python version guard; avoid skewing coverage across versions
    from typing import TypeForm
else:  # pragma: no cover - Python version guard; avoid skewing coverage across versions
    from typing_extensions import TypeForm

from pydantic_to.pt_custom_annotations import (
    PtCustomElasticAnnotation,
    PtCustomTypeScriptAnnotation,
    PtElasticDisableDocValuesField,
    PtElasticFlattenedDictField,
    PtElasticNestedField,
    PtElasticObjectField,
    PtElasticSkipIndexingField,
    PtElasticTextField,
    PtTypescriptDateField,
    PtTypescriptNumberField,
    PtTypescriptReadonlyField,
)


class CustomKeywordMapElasticAnnotation(PtCustomElasticAnnotation):
    """Custom Elasticsearch annotation subclass demonstrating mapping and dynamic template hooks."""

    python_type = Mapping

    @classmethod
    def get_dynamic_templates(
        cls, field_name: str, field_path: str
    ) -> tuple[dict[str, Any], ...]:
        """Return a dynamic template indexing nested map values as keywords."""
        return (
            {
                f"{field_name}_keyword": {
                    "mapping": {"type": "keyword"},
                    "path_match": f"{field_path}.*",
                }
            },
        )

    @classmethod
    def get_new_default_mapping(cls, type_hint: TypeForm[object]) -> dict[str, Any]:
        """Return a strict object mapping for the annotated map field."""
        return {"dynamic": "strict", "type": "object"}


class CustomUppercaseTypescriptAnnotation(PtCustomTypeScriptAnnotation):
    """Custom TypeScript annotation subclass demonstrating replacement and modification hooks."""

    python_type = str

    @classmethod
    def get_new_default_type(cls, type_hint: TypeForm[object]) -> str:
        """Return a string type regardless of the configured string default."""
        return "string"

    @classmethod
    def modify_type(cls, type_hint: TypeForm[object], typescript_type: str) -> str:
        """Restrict the generated string type to uppercase values."""
        return f"Uppercase<{typescript_type}>"


class AllAnnotationsDemoModel(BaseModel):
    """Pydantic model exercising every built-in output annotation and custom subclasses."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    big_text_body: Annotated[str, PtElasticTextField]
    custom_keyword_map: Annotated[dict[str, str], CustomKeywordMapElasticAnnotation]
    custom_uppercase_label: Annotated[str, CustomUppercaseTypescriptAnnotation]
    date_value: Annotated[date, PtTypescriptDateField]
    decimal_number: Annotated[Decimal, PtTypescriptNumberField]
    flattened_metadata: Annotated[dict[str, str], PtElasticFlattenedDictField]
    nested_attributes: Annotated[dict[str, str], PtElasticNestedField]
    object_attributes: Annotated[dict[str, str], PtElasticObjectField]
    readonly_labels: Annotated[list[str], PtTypescriptReadonlyField]
    readonly_numbers: list[Annotated[Decimal, PtTypescriptNumberField]]
    skip_indexed_search_count: Annotated[int, PtElasticSkipIndexingField]
    skip_sort_agg_script_label: Annotated[str, PtElasticDisableDocValuesField]
    stacked_skip_search_and_sort: Annotated[
        str,
        PtElasticSkipIndexingField,
        PtElasticDisableDocValuesField,
    ]
    stacked_typescript_number_and_readonly: Annotated[
        Decimal,
        PtTypescriptNumberField,
        PtTypescriptReadonlyField,
    ]
