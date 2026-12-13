<!-- Avoid H1 (MD041) to make the breadcrumb link a little smaller. -->

<!-- markdownlint-configure-file {"MD041": {"level": 2}} -->

## [How To:](../../examples.md#how-to) Add a custom type for a field.

Use an annotation to give one field the TypeScript type `Uppercase<string>`.

```python
from pathlib import Path
from typing import Annotated

from typing_extensions import TypeForm

from pydantic import BaseModel
from pydantic_to import PtFileConfig, PtOutputType, PtRunner
from pydantic_to.pt_custom_annotations import PtCustomTypeScriptAnnotation


class UppercaseStringType(PtCustomTypeScriptAnnotation):
    python_type = str

    @classmethod
    def get_new_default_type(cls, type_hint: TypeForm[object]) -> str:
        return "Uppercase<string>"


class Company(BaseModel):
    code: Annotated[str, UppercaseStringType]


c = PtFileConfig(file_name="company", models=(Company,))

# Writes schemas/typescript_schemas_company.ts with code: Uppercase<string>;
PtRunner().write_schemas((c,), Path("schemas"), PtOutputType.TYPESCRIPT)
```
