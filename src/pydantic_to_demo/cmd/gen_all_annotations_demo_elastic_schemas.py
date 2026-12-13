"""This command demonstrates Elasticsearch schema and constant generation
for all built-in type annotations and a custom annotation subclass.

Schema and constants are written to: pydantic_to_demo/demo_schemas/

This also serves as an e2e test.
"""

from __future__ import annotations

from pathlib import Path
from typing import Final

from pydantic_to import PtFileConfig, PtOutputType, PtRunner
from pydantic_to_demo.dtos.all_annotations_demo_dtos import AllAnnotationsDemoModel

_DEMO_SCHEMAS_DIR: Final[Path] = Path(__file__).resolve().parent.parent / "demo_schemas"


class GenerateAllAnnotationsElasticSchemasCommand:
    """Generate Elasticsearch demo schemas and constants for all type annotations."""

    def generate_all_annotations_elastic_schemas(
        self, *, output_dir: Path | None = None
    ) -> None:
        """Writes Elasticsearch schema and constants files to: pydantic_to_demo/demo_schemas/"""
        resolved_output_dir = _DEMO_SCHEMAS_DIR if output_dir is None else output_dir
        file_configs = (
            PtFileConfig(
                file_name="all_annotations_demo",
                models=(AllAnnotationsDemoModel,),
            ),
        )

        runner = PtRunner()

        # writes Elasticsearch mappings to pydantic_to_demo/demo_schemas/elastic_schemas_all_annotations_demo.py
        runner.write_schemas(
            file_configs,
            resolved_output_dir,
            PtOutputType.ELASTIC,
        )

        # writes Elasticsearch constants to pydantic_to_demo/demo_schemas/elastic_constants_all_annotations_demo.py
        runner.write_constants(
            file_configs,
            resolved_output_dir,
            PtOutputType.ELASTIC,
        )


if __name__ == "__main__":
    GenerateAllAnnotationsElasticSchemasCommand().generate_all_annotations_elastic_schemas()
