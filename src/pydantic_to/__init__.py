"""Convert Pydantic models, Python dataclasses, and TypedDicts to TypeScript interfaces, Elasticsearch mappings,
and PyArrow schemas.

Currently supported:

- Elasticsearch
    - Pydantic Models to Elasticsearch Mappings and Constants
    - Python Dataclasses to Elasticsearch Mappings and Constants
    - Python TypedDicts to Elasticsearch Mappings and Constants
- OpenSearch (via Elasticsearch with overrides for some field types)
    - Pydantic Models to OpenSearch Mappings and Constants
    - Python Dataclasses to OpenSearch Mappings and Constants
    - Python TypedDicts to OpenSearch Mappings and Constants
- PyArrow (New/Experimental)
    - Pydantic Models to PyArrow Schemas and Constants
    - Python Dataclasses to PyArrow Schemas and Constants
    - Python TypedDicts to PyArrow Schemas and Constants
- TypeScript
    - Pydantic Models to TypeScript Interfaces and Constants
    - Python Dataclasses to TypeScript Interfaces and Constants
    - Python Enums to TypeScript Constants
    - Python TypedDicts to TypeScript Interfaces and Constants
"""

from __future__ import annotations

from pydantic_to import pt_config, pt_custom_annotations, pt_runner
from pydantic_to.pt_config import PtFileConfig, PtOutputType
from pydantic_to.pt_runner import PtRunner

__all__ = (
    "PtFileConfig",
    "PtOutputType",
    "PtRunner",
    "pt_config",
    "pt_custom_annotations",
    "pt_runner",
)
