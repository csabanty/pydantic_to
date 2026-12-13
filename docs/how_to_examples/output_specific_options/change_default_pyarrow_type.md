<!-- Avoid H1 (MD041) to make the breadcrumb link a little smaller. -->

<!-- markdownlint-configure-file {"MD041": {"level": 2}} -->

## [How To:](../../examples.md#how-to) Change the default Arrow type for integer fields.

Use PyArrow `pa.int32()` instead of the default `pa.int64()` for Python `int` fields.

```python
from pathlib import Path

from pydantic import BaseModel
from pydantic_to import PtFileConfig, PtOutputType, PtRunner
from pydantic_to.pt_config import PtPyArrowConfig


class Company(BaseModel):
    employee_count: int


c = PtFileConfig(
    file_name="company",
    models=(Company,),
    # Browse PtPyArrowConfig for other default types you can change.
    pyarrow_config=PtPyArrowConfig(default_int_type="pa.int32()"),
)

# Writes schemas/pyarrow_schemas_company.py with employee_count: pa.int32().
PtRunner().write_schemas((c,), Path("schemas"), PtOutputType.PYARROW)
```
