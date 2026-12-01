"""Elasticsearch Annotated metadata markers for pydantic_to."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeAlias

from pydantic_to.dtos.pt_config import PydanticToOutputType
from pydantic_to.type_annotations.base_type_annotation import BaseTypeAnnotation

# Keep typing.TypeAlias (not PEP 695 `type`) for Python 3.10+ library support.
PydanticToElasticMapping: TypeAlias = dict[str, Any]


class PydanticToElasticAnnotation(BaseTypeAnnotation):
    """Base class for extensible Elasticsearch Annotated metadata.

    Consumers can subclass this class and override get_mapping,
    get_dynamic_templates, or modify_mapping without changing pydantic_to.
    """

    output_type = PydanticToOutputType.ELASTIC

    @classmethod
    def get_dynamic_templates(
        cls, field_name: str, field_path: str
    ) -> tuple[PydanticToElasticMapping, ...]:
        """Return dynamic templates contributed by this annotation."""
        return ()

    @classmethod
    def get_mapping(cls, type_hint: object) -> PydanticToElasticMapping | None:
        """Return a replacement mapping, or None to use normal conversion."""
        return None

    @classmethod
    def modify_mapping(
        cls, type_hint: object, mapping: Mapping[str, Any]
    ) -> PydanticToElasticMapping:
        """Return mapping after applying this annotation's optional modification."""
        return mapping if isinstance(mapping, dict) else dict(mapping)


class PydanticToElasticBigTextField(PydanticToElasticAnnotation):
    """Mark a string field as Elasticsearch text-only (no keyword sub-field).

    Mapping produced:
        {"type": "text"}

    (Default str without this marker is text + keyword multi-field.)

    Used for very long strings that exceed the 32KB limit for keyword fields.

    Detected by pydantic_to TypeConverterElastic to generate ES mappings that don't include keywords.
    """

    python_type = str

    @classmethod
    def modify_mapping(
        cls, type_hint: object, mapping: Mapping[str, Any]
    ) -> PydanticToElasticMapping:
        """Remove keyword multi-fields from text mappings."""
        if mapping.get("type") == "text" and "fields" in mapping:
            return {"type": "text"}

        return mapping if isinstance(mapping, dict) else dict(mapping)


class PydanticToElasticFlattenedDictField(PydanticToElasticAnnotation):
    """Mark a dict field as Elasticsearch flattened.

    Mapping produced:
        {"type": "flattened"}

    Detected by pydantic_to TypeConverterElastic to generate ES mappings.

    Flattened stores dynamic key/value dicts without creating a mapping entry per key.

    Pros: avoids mapping explosion / ES max fields limit; no schema needed for dynamic keys.
    Cons: no per-key schema/mappings; filtering and some query operations perform worse.

    Prefer this when you never need to filter on individual keys and keys are dynamic/open-ended
    (e.g. feedback_reason_intensity_map).
    """

    python_type = Mapping

    @classmethod
    def get_mapping(cls, type_hint: object) -> PydanticToElasticMapping:
        """Return the flattened mapping."""
        return {"type": "flattened"}


class PydanticToElasticNestedField(PydanticToElasticAnnotation):
    """Mark a dict field as Elasticsearch nested.

    Mapping produced:
        {"type": "nested"}

    Detected by pydantic_to TypeConverterElastic to generate ES mappings.

    Nested indexes each object in an array/dict as an independent hidden document so
    multi-field queries don't cross-match across siblings.

    Pros: correct AND queries across sibling fields (e.g. title=A AND desc=B for list items).
    Cons: more awkward querying; more resource-intensive indexes.

    Prefer this for list[object]/dict shapes that need independent-object filtering.
    """

    python_type = Mapping

    @classmethod
    def get_mapping(cls, type_hint: object) -> PydanticToElasticMapping:
        """Return the nested mapping."""
        return {"type": "nested"}


class PydanticToElasticObjectField(PydanticToElasticAnnotation):
    """Mark a dict field as Elasticsearch object.

    Mapping produced:
        {"type": "object"}

    Detected by pydantic_to TypeConverterElastic to generate ES mappings.

    Object is ES's default for JSON objects / Pydantic models with known properties.

    Pros: full schema/mappings; normal query/filter support on known sub-fields.
    Cons: each unique key becomes a mapped field (mapping explosion risk for open-ended keys);
    list-of-object AND queries can cross-match across siblings (use nested for that).

    Prefer this for dicts/objects with a known, finite set of keys.
    """

    python_type = Mapping

    @classmethod
    def get_mapping(cls, type_hint: object) -> PydanticToElasticMapping:
        """Return the object mapping."""
        return {"type": "object"}


class PydanticToElasticSkipIndexedSearch(PydanticToElasticAnnotation):
    """Disable Elasticsearch indexed search for a field (index: false).

    Mapping produced (merged onto the field's base mapping):
        {..., "index": false}

    Example on a default str field:
        {"type": "text", "fields": {"keyword": {"type": "keyword"}}, "index": false}

    Detected by pydantic_to TypeConverterElastic to generate ES mappings.

    The field remains in `_source`. Depending on field type and whether
    doc values are enabled, it may still support sorting, aggregations,
    scripts, and slower value-based queries.

    Use this for fields that do not need normal indexed search/filtering.
    This can reduce index size and indexing work.

    Examples of filters it degrades or completely eliminates if added:

        {"term": {"status.keyword": "active"}}
        {"match": {"description": "federal reserve"}}
        {"match_phrase": {"description": "interest rate cut"}}
        {"prefix": {"company.keyword": "micro"}}
        {"wildcard": {"company.keyword": "*soft*"}}
        {"regexp": {"company.keyword": "micro.*"}}
        {"range": {"published_at": {"gte": "2026-01-01"}}}
    """

    python_type = None

    @classmethod
    def modify_mapping(
        cls, type_hint: object, mapping: Mapping[str, Any]
    ) -> PydanticToElasticMapping:
        """Disable indexed search on the mapping."""
        return {**mapping, "index": False}


class PydanticToElasticSkipSortAggScript(PydanticToElasticAnnotation):
    """Disable Elasticsearch doc_values on keyword mappings for a field.

    Mapping produced (merged onto keyword mappings only):
        {..., "doc_values": false}

    Example on a default str field (text + keyword multi-field):
        {
            "type": "text",
            "fields": {"keyword": {"type": "keyword", "doc_values": false}},
        }

    Detected by pydantic_to TypeConverterElastic to generate ES mappings.

    Disables the normal efficient path for sorting, aggregations, and
    scripts that access field values. The field may still be searchable
    if indexed, and remains available in `_source`.

    Use this for fields that do not need sorting, aggregations, or
    field-value scripting. This can reduce disk usage and indexing overhead.

    Examples of aggregations it degrades or completely eliminates if added:

        "aggs": {
          "by_industry": {
            "terms": {"field": "industry.keyword"}
          }
        }

        "aggs": {
          "avg_score": {
            "avg": {"field": "score"}
          }
        }

    That includes most normal field-value aggregations: terms, avg, sum, min, max, stats, percentiles, histograms, etc.
    Same story for sorting and scripts that do doc['field'].value.
    """

    python_type = None

    @classmethod
    def modify_mapping(
        cls, type_hint: object, mapping: Mapping[str, Any]
    ) -> PydanticToElasticMapping:
        """Disable doc_values on keyword mappings and keyword multi-fields."""
        if mapping.get("type") == "keyword":
            return {**mapping, "doc_values": False}

        fields = mapping.get("fields")
        if not isinstance(fields, Mapping):
            return mapping if isinstance(mapping, dict) else dict(mapping)

        keyword_field = fields.get("keyword")
        if (
            not isinstance(keyword_field, Mapping)
            or keyword_field.get("type") != "keyword"
        ):
            return mapping if isinstance(mapping, dict) else dict(mapping)

        return {
            **mapping,
            "fields": {
                **fields,
                "keyword": {**keyword_field, "doc_values": False},
            },
        }
