<!-- Avoid H1 (MD041) to make the breadcrumb link a little smaller. -->

<!-- markdownlint-configure-file {"MD041": {"level": 2}} -->

## [How To:](../../examples.md#how-to) Add a custom Arrow type for a field.

Use an annotation to give one field the PyArrow type `pa.binary(16)`.

```python
from pathlib import Path
from typing import Annotated

from typing_extensions import TypeForm

from pydantic import BaseModel
from pydantic_to import PtFileConfig, PtOutputType, PtRunner
from pydantic_to.pt_custom_annotations import PtCustomPyArrowAnnotation


class FixedIdentifierType(PtCustomPyArrowAnnotation):
    python_type = bytes

    @classmethod
    def get_new_default_type(cls, type_hint: TypeForm[object]) -> str:
        return "pa.binary(16)"


class Company(BaseModel):
    identifier: Annotated[bytes, FixedIdentifierType]


c = PtFileConfig(file_name="company", models=(Company,))

# Writes schemas/pyarrow_schemas_company.py with identifier: pa.binary(16).
PtRunner().write_schemas((c,), Path("schemas"), PtOutputType.PYARROW)
```
