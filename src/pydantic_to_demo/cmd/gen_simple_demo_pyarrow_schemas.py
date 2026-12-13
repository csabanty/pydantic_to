"""This command demonstrates PyArrow schema and constant generation.

Schema and constants are written to: pydantic_to_demo/demo_schemas/
"""

from __future__ import annotations

from pathlib import Path
from typing import Final

from pydantic_to import PtFileConfig, PtOutputType, PtRunner
from pydantic_to_demo.dtos.simple_demo_dtos import DemoCompany

_DEMO_SCHEMAS_DIR: Final[Path] = Path(__file__).resolve().parent.parent / "demo_schemas"


class GenerateSimplePyArrowSchemasCommand:
    """Generate PyArrow demo schemas and constants."""

    def generate_simple_pyarrow_schemas(
        self, *, output_dir: Path | None = None
    ) -> None:
        """Writes PyArrow schema and constants files to: pydantic_to_demo/demo_schemas/"""
        resolved_output_dir = _DEMO_SCHEMAS_DIR if output_dir is None else output_dir
        file_configs = (
            PtFileConfig(
                file_name="simple_demo",
                models=(DemoCompany,),
            ),
        )

        runner = PtRunner()

        # writes PyArrow schemas to pydantic_to_demo/demo_schemas/pyarrow_schemas_simple_demo.py
        runner.write_schemas(
            file_configs,
            resolved_output_dir,
            PtOutputType.PYARROW,
        )

        # writes PyArrow constants to pydantic_to_demo/demo_schemas/pyarrow_constants_simple_demo.py
        runner.write_constants(
            file_configs,
            resolved_output_dir,
            PtOutputType.PYARROW,
        )


if __name__ == "__main__":
    GenerateSimplePyArrowSchemasCommand().generate_simple_pyarrow_schemas()
