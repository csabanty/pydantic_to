<!-- Avoid H1 (MD041) to make the breadcrumb link a little smaller. -->

<!-- markdownlint-configure-file {"MD041": {"level": 2}} -->

## [How To:](../../examples.md#how-to) Add a dynamic template for a field.

Map every price under `prices` as `double`, even when sent as a string like `"19.99"`, so it supports numeric sorting
and range queries.

```python
from pathlib import Path
from typing import Annotated, Any

from pydantic import BaseModel
from pydantic_to import PtFileConfig, PtOutputType, PtRunner
from pydantic_to.pt_config import PtElasticConfig
from pydantic_to.pt_custom_annotations import PtCustomElasticAnnotation


class PriceNumberTemplate(PtCustomElasticAnnotation):
    python_type = dict

    @classmethod
    def get_dynamic_templates(
        cls, field_name: str, field_path: str
    ) -> tuple[dict[str, Any], ...]:
        return (
            {
                "prices_as_numbers": {
                    # Matches prices.usd, prices.eur, and any other currency key.
                    "path_match": "prices.*",
                    # Store each price as a number instead of text.
                    "mapping": {"type": "double"},
                }
            },
        )


class Company(BaseModel):
    # Example input: {"usd": "19.99", "eur": "18.50"}.
    prices: Annotated[dict[str, str], PriceNumberTemplate]


c = PtFileConfig(
    file_name="company",
    models=(Company,),
    # Map prices itself as an object; the template above handles its unknown child fields.
    elastic_config=PtElasticConfig(default_dict_mapping={"type": "object", "dynamic": True}),
)

# Writes schemas/elastic_schemas_company.py with a dynamic template for prices.*.
PtRunner().write_schemas((c,), Path("schemas"), PtOutputType.ELASTIC)
```
