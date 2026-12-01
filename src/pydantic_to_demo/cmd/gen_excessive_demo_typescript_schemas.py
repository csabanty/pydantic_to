"""Writes TypeScript schema and constants files to: pydantic_to_demo/demo_schemas/

This is also kind of an extensive e2e test. See ExcessiveDemoModel/etc for examples of most conceivable types.
"""

from __future__ import annotations

from pathlib import Path
from typing import Final

from pydantic_to import PydanticToFileConfig, PydanticToOutputType, PydanticToRunner
from pydantic_to_demo.excessive_demo_dtos import (
    ExcessiveDemoModel,
    ExcessiveDemoPydanticDataclass,
    ExcessiveDemoStdDataclass,
)

_DEMO_SCHEMAS_DIR: Final[Path] = Path(__file__).resolve().parent.parent / "demo_schemas"


class GenExcessiveDemoTypeScriptSchemasCommand:
    """Generate TypeScript excessive e2e demo schemas via pydantic_to."""

    def generate_excessive_demo_typescript_schemas(
        self, *, output_dir: Path | None = None
    ) -> None:
        """Writes TypeScript schema and constants files to: pydantic_to_demo/demo_schemas/"""
        resolved_output_dir = (
            output_dir if output_dir is not None else _DEMO_SCHEMAS_DIR
        )
        pt_file_configs = (
            PydanticToFileConfig(
                file_name="excessive_demo",
                models=(
                    ExcessiveDemoModel,
                    ExcessiveDemoPydanticDataclass,
                    ExcessiveDemoStdDataclass,
                ),
            ),
        )
        PydanticToRunner().write_schemas_and_constants(
            pt_file_configs,
            resolved_output_dir,
            PydanticToOutputType.TYPESCRIPT,
        )


if __name__ == "__main__":
    GenExcessiveDemoTypeScriptSchemasCommand().generate_excessive_demo_typescript_schemas()
