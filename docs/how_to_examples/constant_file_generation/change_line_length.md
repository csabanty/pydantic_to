<!-- Avoid H1 (MD041) to make the breadcrumb link a little smaller. -->

<!-- markdownlint-configure-file {"MD041": {"level": 2}} -->

## [How To:](../../examples.md#how-to) Change the soft-wrap line length for constants files.

Wrap long constant entries onto multiple lines with a smaller soft limit.

```python
from pathlib import Path

from pydantic import BaseModel
from pydantic_to import PtFileConfig, PtOutputType, PtRunner
from pydantic_to.pt_config import PtConstantsConfig


class Company(BaseModel):
    registered_company_name: str


c = PtFileConfig(
    file_name="company",
    models=(Company,),
    constants_config=PtConstantsConfig(line_length=40),
)

# Writes schemas/typescript_constants_company.ts with the long entry wrapped.
PtRunner().write_constants((c,), Path("schemas"), PtOutputType.TYPESCRIPT)
```
