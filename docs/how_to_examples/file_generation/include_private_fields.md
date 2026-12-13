<!-- Avoid H1 (MD041) to make the breadcrumb link a little smaller. -->

<!-- markdownlint-configure-file {"MD041": {"level": 2}} -->

## [How To:](../../examples.md#how-to) Include private or protected fields in your schemas.

Include underscore-prefixed attributes from Pydantic models and dataclasses.

```python
from dataclasses import dataclass
from pathlib import Path
from typing import ClassVar

from pydantic import BaseModel
from pydantic_to import PtFileConfig, PtOutputType, PtRunner
from pydantic_to.pt_config import PtFieldsConfig


class CompanyModel(BaseModel):
    category: ClassVar[str] = "company"
    name: str
    __schema_version__: str
    _internal_code: str
    __private_code: str


@dataclass
class CompanyDataclass:
    category: ClassVar[str] = "company"  # ClassVar annotations currently generate TypeScript unknown.
    name: str
    __schema_version__: str
    _internal_code: str
    __private_code: str


c = PtFileConfig(
    file_name="company",
    models=(CompanyModel, CompanyDataclass),
    fields_config=PtFieldsConfig(
        # Includes vars like __schema_version__.
        skip_dunder_vars=False,
        # Includes annotated class vars like category, which is not a model or dataclass field.
        skip_non_model_fields=False,
        # Includes vars like __private_code (renamed to _CompanyModel__private_code by Python).
        skip_private_vars=False,
        # Includes vars like _internal_code.
        skip_protected_vars=False,
    ),
)

# Writes schemas/typescript_schemas_company.ts with an interface for each class.
PtRunner().write_schemas((c,), Path("schemas"), PtOutputType.TYPESCRIPT)
```
