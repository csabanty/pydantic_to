"""This command demonstrates PyArrow schema and constant generation
for a variety of non-simple field types including:

-nesting
-recursive
-Self
-unions

and many others.

Schema and constants are written to: pydantic_to_demo/demo_schemas/

This also serves as an e2e test.
"""

from __future__ import annotations

from pathlib import Path
from typing import Final

from pydantic_to import PtFileConfig, PtOutputType, PtRunner
from pydantic_to_demo.dtos.excessive_demo_dtos import (
    ExcessiveDemoIntEnum,
    ExcessiveDemoPlainEnum,
    ExcessiveDemoStrEnum,
)
from pydantic_to_demo.dtos.excessive_demo_dtos_dataclass import (
    ExcessiveDemoPydanticDataclass,
    ExcessiveDemoStdDataclass,
)
from pydantic_to_demo.dtos.excessive_demo_dtos_pydantic import ExcessiveDemoModel
from pydantic_to_demo.dtos.excessive_demo_dtos_typedict import ExcessiveDemoTypedDict

_DEMO_SCHEMAS_DIR: Final[Path] = Path(__file__).resolve().parent.parent / "demo_schemas"


class GenerateExcessivePyArrowSchemasCommand:
    """Generate PyArrow excessive e2e demo schemas and constants."""

    def generate_excessive_pyarrow_schemas(
        self, *, output_dir: Path | None = None
    ) -> None:
        """Writes PyArrow schema and constants files to: pydantic_to_demo/demo_schemas/"""
        resolved_output_dir = _DEMO_SCHEMAS_DIR if output_dir is None else output_dir
        file_configs = (
            PtFileConfig(
                file_name="excessive_demo",
                models=(
                    ExcessiveDemoIntEnum,
                    ExcessiveDemoModel,
                    ExcessiveDemoPlainEnum,
                    ExcessiveDemoPydanticDataclass,
                    ExcessiveDemoStdDataclass,
                    ExcessiveDemoStrEnum,
                    ExcessiveDemoTypedDict,
                ),
            ),
        )

        runner = PtRunner()

        # writes PyArrow schemas to pydantic_to_demo/demo_schemas/pyarrow_schemas_excessive_demo.py
        runner.write_schemas(
            file_configs,
            resolved_output_dir,
            PtOutputType.PYARROW,
        )

        # writes PyArrow constants to pydantic_to_demo/demo_schemas/pyarrow_constants_excessive_demo.py
        runner.write_constants(
            file_configs,
            resolved_output_dir,
            PtOutputType.PYARROW,
        )


if __name__ == "__main__":
    GenerateExcessivePyArrowSchemasCommand().generate_excessive_pyarrow_schemas()
