"""Griffe extension: append Pydantic Field(examples=...) into attribute docs.

griffe-fieldz already injects Field name/type/description/default into Attributes.
This extension runs afterward and appends examples from pydantic FieldInfo so the
API docs can show them without duplicating values in the description text.
"""

from __future__ import annotations

from typing import Any

from griffe import (
    Class,
    DocstringSectionAttributes,
    Extension,
    ObjectNode,
    dynamic_import,
    get_logger,
)

logger = get_logger("pydantic_field_examples")


def _format_examples(examples: list[Any]) -> str:
    """Render Field examples as a short Markdown clause."""
    rendered = ", ".join(f"`{example!r}`" for example in examples)
    return f"Examples: {rendered}."


class PydanticFieldExamplesExtension(Extension):
    """Append `Field(examples=...)` onto griffe-fieldz attribute descriptions."""

    def on_class_members(
        self,
        *,
        node: Any,
        cls: Class,
        agent: Any,
        **kwargs: Any,
    ) -> None:
        """Append Field examples onto Attributes injected for Pydantic models."""
        # Runtime FieldInfo lives on the imported class; skip inspector-only nodes.
        if isinstance(node, ObjectNode):
            return

        try:
            runtime_obj = dynamic_import(cls.path)
        except ImportError:
            # No importable class means no model_fields to read examples from.
            return

        model_fields = getattr(runtime_obj, "model_fields", None)
        # Non-Pydantic classes (or empty models) have nothing to annotate.
        if not isinstance(model_fields, dict) or not model_fields:
            return

        docstring = cls.docstring
        # fieldz writes into the class docstring; without one there is nowhere to append.
        if docstring is None:
            return

        for section in docstring.parsed:
            # Only Attributes sections hold the injected Field entries.
            if not isinstance(section, DocstringSectionAttributes):
                continue

            for item in section.value:
                field_info = model_fields.get(item.name)
                # Docstring attribute is not a Pydantic field (e.g. enum member).
                if field_info is None:
                    continue

                examples = getattr(field_info, "examples", None)
                # Field() omitted examples=; leave the description unchanged.
                if not examples:
                    continue

                examples_clause = _format_examples(list(examples))
                description = (item.description or "").rstrip()
                # Already annotated (rebuild / second pass); avoid duplicating Examples.
                if examples_clause in description:
                    continue

                item.description = (
                    f"{description}\n\n{examples_clause}"
                    if description
                    else examples_clause
                )
