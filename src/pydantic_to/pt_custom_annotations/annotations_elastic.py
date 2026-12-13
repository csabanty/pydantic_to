"""Elasticsearch Annotated metadata markers for pydantic_to."""

from __future__ import annotations

import sys
from abc import ABC
from collections.abc import Mapping
from typing import Any, Final, TypeAlias

from pydantic_to.pt_config.pt_config import PtOutputType
from pydantic_to.pt_custom_annotations.base_type_annotation import (
    BaseCustomTypeAnnotation,
)

if sys.version_info >= (
    3,
    15,
):  # pragma: no cover - Python version guard; avoid skewing coverage across versions
    from typing import TypeForm
else:  # pragma: no cover - Python version guard; avoid skewing coverage across versions
    from typing_extensions import TypeForm

# Internal to pydantic_to code only; generated schema files emit plain dict[str, Any]
# so consumers stay decoupled from pydantic_to.
#
# Keep typing.TypeAlias (not PEP 695 `type`) for Python 3.10+ library support.
PtElasticMapping: TypeAlias = dict[str, Any]

# Common Elasticsearch field types that do not support top-level doc_values.
# Text fields with a keyword multi-field are handled separately by disabling doc_values on fields.keyword.
_UNSUPPORTED_DOC_VALUES_TYPES: Final[frozenset[str]] = frozenset(
    {
        "alias",
        "binary",
        "completion",
        "dense_vector",
        "geo_shape",
        "join",
        "nested",
        "object",
        "percolator",
        "search_as_you_type",
        "text",
    }
)


class PtCustomElasticAnnotation(BaseCustomTypeAnnotation, ABC):
    """Abstract base class to define an Elasticsearch field annotation.

    Subclass this to replace a field's base mapping, modify the converted mapping,
    or add dynamic templates for a field.
    """

    output_type = PtOutputType.ELASTIC
    """Target output format for Elasticsearch annotations (`PtOutputType.ELASTIC`)."""

    @classmethod
    def get_dynamic_templates(
        cls, field_name: str, field_path: str
    ) -> tuple[PtElasticMapping, ...]:
        """Return Elasticsearch dynamic templates contributed by this annotation.

        Args:
            field_name: Leaf field name on the model, e.g. 'scores'.
            field_path: Dotted field path from the root model, e.g. 'metrics.scores'.

        Returns:
            Dynamic template dicts contributed by this annotation.

        Examples:
            >>> from pydantic_to.pt_custom_annotations import PtElasticTextField

            >>> PtElasticTextField.get_dynamic_templates("summary", "article.summary")
            ()
        """
        return ()

    @classmethod
    def get_new_default_mapping(
        cls, type_hint: TypeForm[object]
    ) -> PtElasticMapping | None:
        """Return a replacement Elasticsearch mapping, or None to use the default mapping.

        Runs before default type conversion to supply the field's base mapping
        (e.g. flattened or nested for dict fields that have no default mapping).

        modify_mapping then runs to potentially modify it.

        Only one annotation can supply a new default mapping. For stacking use modify_mapping.

        Args:
            type_hint: The field type hint being converted, e.g. dict[str, int].

        Returns:
            Replacement mapping dict, or None to use the default mapping.

        Examples:
            >>> from pydantic_to.pt_custom_annotations import PtElasticSkipIndexingField

            >>> PtElasticSkipIndexingField.get_new_default_mapping(str) is None
            True
        """
        return None

    @classmethod
    def modify_mapping(
        cls, type_hint: TypeForm[object], mapping: Mapping[str, Any]
    ) -> PtElasticMapping:
        """Return mapping after applying this annotation's optional modification.

        Runs after the base mapping is chosen (either from get_new_default_mapping or the default mapping)
        to tweak or enrich it (e.g. adding index: False).

        Multiple annotations can implement modify_mapping and stack in annotation order.

        Args:
            type_hint: The field type hint that produced mapping.
            mapping: Base Elasticsearch mapping produced before applying this annotation.

        Returns:
            Modified Elasticsearch mapping dict.

        Examples:
            >>> from pydantic_to.pt_custom_annotations import PtElasticFlattenedDictField

            >>> PtElasticFlattenedDictField.modify_mapping(
            ...     dict[str, int], {"type": "flattened"}
            ... )
            {'type': 'flattened'}
        """
        # ensure a dict is returned
        return mapping if isinstance(mapping, dict) else dict(mapping)


class PtElasticDisableDocValuesField(PtCustomElasticAnnotation):
    """Disable Elasticsearch doc_values for a field (or its keyword multi-field).

    Mapping produced:
        {..., "doc_values": false}

    Example:
        - Before: {"type": "long"}
        - After: {"type": "long", "doc_values": false}

    Disables the normal efficient path for sorting, aggregations, and
    scripts that access field values. The field may still be searchable
    if indexed, and remains available in _source.

    Use this for fields that do not need sorting, aggregations, or
    field-value scripting. This can reduce disk usage and indexing overhead.

    Examples of aggregations it degrades or completely eliminates if added:

        - "aggs": {"by_industry": {"terms": {"field": "industry.keyword"}}}
        - "aggs": {"avg_score": {"avg": {"field": "score"}}}

    That includes most normal field-value aggregations: terms, avg, sum, min, max, stats, percentiles, histograms, etc.
    This is also true for sorting and scripts that use doc['field'].value.
    """

    python_type = None
    """Accepted Python field base type, or None to accept any type."""

    @classmethod
    def modify_mapping(
        cls, type_hint: TypeForm[object], mapping: Mapping[str, Any]
    ) -> PtElasticMapping:
        """Disable doc_values on supported field mappings and text+keyword multi-fields.

        Args:
            type_hint: The field type hint that produced mapping.
            mapping: Base Elasticsearch mapping for the field.

        Returns:
            Mapping with 'doc_values' disabled.

        Raises:
            ValueError: If the Elasticsearch field type does not support doc_values (e.g. plain text, object, nested, binary).

        Examples:
            >>> from pydantic_to.pt_custom_annotations import PtElasticDisableDocValuesField

            >>> PtElasticDisableDocValuesField.modify_mapping(int, {"type": "long"})
            {'type': 'long', 'doc_values': False}

            >>> PtElasticDisableDocValuesField.modify_mapping(
            ...     str, {"type": "text", "fields": {"keyword": {"type": "keyword"}}}
            ... )
            {'type': 'text', 'fields': {'keyword': {'type': 'keyword', 'doc_values': False}}}
        """
        mapping_type = mapping.get("type")

        # Text multi-field with a keyword sub-field, e.g. {"type": "text", "fields": {"keyword": {"type": "keyword"}}}.
        if mapping_type == "text":
            fields = mapping.get("fields")
            if isinstance(fields, Mapping):
                keyword_field = fields.get("keyword")
                if (
                    isinstance(keyword_field, Mapping)
                    and keyword_field.get("type") == "keyword"
                ):
                    return {
                        **mapping,
                        "fields": {
                            **fields,
                            "keyword": {**keyword_field, "doc_values": False},
                        },
                    }

        if (
            not isinstance(mapping_type, str)
            or mapping_type in _UNSUPPORTED_DOC_VALUES_TYPES
        ):
            raise ValueError(
                f"{cls.__name__} cannot disable doc_values on Elasticsearch field type {mapping_type!r}; "
                f"got mapping={dict(mapping)!r} for type_hint={type_hint!r}"
            )

        # Supported non-analyzed field, e.g. {"type": "keyword"}, {"type": "long"}, {"type": "date"}, {"type": "flattened"}.
        return {**mapping, "doc_values": False}


class PtElasticFlattenedDictField(PtCustomElasticAnnotation):
    """Mark a dict field as Elasticsearch flattened (rather than object or nested).

    Mapping produced:
        {"type": "flattened"}

    Flattened stores dynamic key/value dicts without creating a mapping entry per key.

    - Pros: avoids mapping explosion / ES max fields limit; no schema needed for dynamic keys.
    - Cons: no per-key schema/mappings; filtering and some query operations perform worse.

    Prefer this when you never need to filter on individual keys and keys are dynamic/open-ended.
    """

    python_type = Mapping
    """Accepted Python field base type (`Mapping`)."""

    @classmethod
    def get_new_default_mapping(cls, type_hint: TypeForm[object]) -> PtElasticMapping:
        """Return the Elasticsearch flattened field mapping.

        Args:
            type_hint: The mapping field type hint being converted, e.g. dict[str, int].

        Returns:
            Mapping dict {'type': 'flattened'}.

        Examples:
            >>> from pydantic_to.pt_custom_annotations import PtElasticFlattenedDictField

            >>> PtElasticFlattenedDictField.get_new_default_mapping(dict[str, int])
            {'type': 'flattened'}
        """
        return {"type": "flattened"}


class PtElasticKeywordField(PtCustomElasticAnnotation):
    """Mark a string field as Elasticsearch keyword-only (rather than text or keyword + text).

    Mapping produced:
        {"type": "keyword"}

    Use this for exact-match identifiers, statuses, or tags that do not need full-text search.
    """

    python_type = str
    """Accepted Python field base type (`str`)."""

    @classmethod
    def get_new_default_mapping(cls, type_hint: TypeForm[object]) -> PtElasticMapping:
        """Return the Elasticsearch keyword field mapping.

        Args:
            type_hint: The string field type hint being converted.

        Returns:
            Mapping dict {'type': 'keyword'}.

        Examples:
            >>> from pydantic_to.pt_custom_annotations import PtElasticKeywordField

            >>> PtElasticKeywordField.get_new_default_mapping(str)
            {'type': 'keyword'}
        """
        return {"type": "keyword"}


class PtElasticNestedField(PtCustomElasticAnnotation):
    """Mark a dict field as Elasticsearch nested (rather than flattened or object).

    Mapping produced:
        {"type": "nested"}

    Nested indexes each object in an array/dict as an independent hidden document so
    multi-field queries don't cross-match across siblings.

    - Pros: correct AND queries across sibling fields (e.g. title=A AND desc=B for list items).
    - Cons: more awkward querying; more resource-intensive indexes.

    Prefer this for list[object]/dict shapes that need independent-object filtering.
    """

    python_type = Mapping
    """Accepted Python field base type (`Mapping`)."""

    @classmethod
    def get_new_default_mapping(cls, type_hint: TypeForm[object]) -> PtElasticMapping:
        """Return the Elasticsearch nested field mapping.

        Args:
            type_hint: The mapping field type hint being converted, e.g. dict[str, int].

        Returns:
            Mapping dict {'type': 'nested'}.

        Examples:
            >>> from pydantic_to.pt_custom_annotations import PtElasticNestedField

            >>> PtElasticNestedField.get_new_default_mapping(dict[str, int])
            {'type': 'nested'}
        """
        return {"type": "nested"}


class PtElasticObjectField(PtCustomElasticAnnotation):
    """Mark a dict field as Elasticsearch object (rather than flattened or nested).

    Mapping produced:
        {"type": "object"}

    Object is ES's default for JSON objects / Pydantic models, dataclasses, and TypedDicts with known properties.

    - Pros: full schema/mappings; normal query/filter support on known sub-fields.
    - Cons: each unique key becomes a mapped field (mapping explosion risk for open-ended keys);
      list-of-object AND queries can cross-match across siblings (use nested for that).

    Prefer this for dicts/objects with a known, finite set of keys.
    """

    python_type = Mapping
    """Accepted Python field base type (`Mapping`)."""

    @classmethod
    def get_new_default_mapping(cls, type_hint: TypeForm[object]) -> PtElasticMapping:
        """Return the Elasticsearch object field mapping.

        Args:
            type_hint: The mapping field type hint being converted, e.g. dict[str, int].

        Returns:
            Mapping dict {'type': 'object'}.

        Examples:
            >>> from pydantic_to.pt_custom_annotations import PtElasticObjectField

            >>> PtElasticObjectField.get_new_default_mapping(dict[str, int])
            {'type': 'object'}
        """
        return {"type": "object"}


class PtElasticSkipIndexingField(PtCustomElasticAnnotation):
    """Disable Elasticsearch indexed search for a field (index: false).

    Mapping produced (merged onto the field's base mapping):
        {..., "index": false}

    Example:
        - Before: {"type": "text"}
        - After: {"type": "text", "index": false}

    The field remains in _source. Depending on field type and whether
    doc values are enabled, it may still support sorting, aggregations,
    scripts, and slower value-based queries.

    Use this for fields that do not need normal indexed search/filtering.
    This can reduce index size and indexing work.

    Examples of filters it degrades or completely eliminates if added:

        - {"term": {"status.keyword": "pydantic"}}
        - {"match": {"description": "pydantic"}}
        - {"match_phrase": {"description": "pydantic"}}
        - {"prefix": {"company.keyword": "pydantic"}}
        - {"wildcard": {"company.keyword": "*ydanti*"}}
        - {"regexp": {"company.keyword": "pydan.*"}}
        - {"range": {"published_at": {"gte": "2026-01-01"}}}
    """

    python_type = None
    """Accepted Python field base type, or None to accept any type."""

    @classmethod
    def modify_mapping(
        cls, type_hint: TypeForm[object], mapping: Mapping[str, Any]
    ) -> PtElasticMapping:
        """Disable indexed search on mapping by setting index to False.

        Args:
            type_hint: The field type hint that produced mapping.
            mapping: Base Elasticsearch mapping for the field.

        Returns:
            Copy of mapping with 'index' set to False.

        Examples:
            >>> from pydantic_to.pt_custom_annotations import PtElasticSkipIndexingField

            >>> PtElasticSkipIndexingField.modify_mapping(int, {"type": "long"})
            {'type': 'long', 'index': False}
        """
        return {**mapping, "index": False}


class PtElasticTextAndKeywordField(PtCustomElasticAnnotation):
    """Mark a string field as Elasticsearch text + keyword multi-field (rather than text-only or keyword-only).

    Mapping produced:
        {"type": "text", "fields": {"keyword": {"type": "keyword", "ignore_above": 256}}}

    Use this when a field needs both full-text search and exact-match filtering or aggregations.
    """

    python_type = str
    """Accepted Python field base type (`str`)."""

    @classmethod
    def get_new_default_mapping(cls, type_hint: TypeForm[object]) -> PtElasticMapping:
        """Return the Elasticsearch text + keyword multi-field mapping.

        Args:
            type_hint: The string field type hint being converted.

        Returns:
            Mapping dict with text type and keyword sub-field.

        Examples:
            >>> from pydantic_to.pt_custom_annotations import PtElasticTextAndKeywordField

            >>> PtElasticTextAndKeywordField.get_new_default_mapping(str)
            {'type': 'text', 'fields': {'keyword': {'type': 'keyword', 'ignore_above': 256}}}
        """
        return {
            "type": "text",
            "fields": {"keyword": {"type": "keyword", "ignore_above": 256}},
        }


class PtElasticTextField(PtCustomElasticAnnotation):
    """Mark a string field as Elasticsearch text-only (rather than keyword or keyword + text).

    Mapping produced:
        {"type": "text"}

    Use this for long full-text strings that do not need a keyword sub-field.
    """

    python_type = str
    """Accepted Python field base type (`str`)."""

    @classmethod
    def get_new_default_mapping(cls, type_hint: TypeForm[object]) -> PtElasticMapping:
        """Return the Elasticsearch text field mapping.

        Args:
            type_hint: The string field type hint being converted.

        Returns:
            Mapping dict {'type': 'text'}.

        Examples:
            >>> from pydantic_to.pt_custom_annotations import PtElasticTextField

            >>> PtElasticTextField.get_new_default_mapping(str)
            {'type': 'text'}
        """
        return {"type": "text"}
