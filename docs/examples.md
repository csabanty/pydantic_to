# Examples

## Quick Start

This example generates Elasticsearch, PyArrow, and TypeScript schemas and constants for a Company Pydantic model.

```python
from pathlib import Path
from pydantic import BaseModel
from pydantic_to import PtFileConfig, PtOutputType, PtRunner

class Company(BaseModel):
    name: str
    employee_count: int

c = PtFileConfig(file_name="company", models=(Company,),)
output_dir = Path("/Users/me/my_project/schemas/")

runner = PtRunner()

# Generates /Users/me/my_project/schemas/elastic_schemas_company.py
runner.write_schemas((c,), output_dir, PtOutputType.ELASTIC)
# Generates /Users/me/my_project/schemas/elastic_constants_company.py
runner.write_constants((c,), output_dir, PtOutputType.ELASTIC)

# Generates /Users/me/my_project/schemas/pyarrow_schemas_company.py
runner.write_schemas((c,), output_dir, PtOutputType.PYARROW)
# Generates /Users/me/my_project/schemas/pyarrow_constants_company.py
runner.write_constants((c,), output_dir, PtOutputType.PYARROW)

# Generates /Users/me/my_project/schemas/typescript_schemas_company.ts
runner.write_schemas((c,), output_dir, PtOutputType.TYPESCRIPT)
# Generates /Users/me/my_project/schemas/typescript_constants_company.ts
runner.write_constants((c,), output_dir, PtOutputType.TYPESCRIPT)
```

## How To

- File Generation
    - [Add custom fields to your schemas that don't exist on the Python models.](how_to_examples/file_generation/add_custom_fields.md)
    - [Change style options like indentation or sorting.](how_to_examples/file_generation/change_style_options.md)
    - [Change the output file names for schema or constants files.](how_to_examples/file_generation/change_output_file_names.md)
    - [Include private or protected fields in your schemas.](how_to_examples/file_generation/include_private_fields.md)
- Constant File Generation
    - [Adjust the names of constant variables.](how_to_examples/constant_file_generation/adjust_constant_names.md)
    - [Change the soft-wrap line length for constants files.](how_to_examples/constant_file_generation/change_line_length.md)
- Output-Specific Options
    - Elasticsearch
        - [Add a custom mapping for a field.](how_to_examples/output_specific_options/add_custom_mapping.md)
        - [Add a dynamic template for a field.](how_to_examples/output_specific_options/add_dynamic_template.md)
        - [Change the default mapping for string fields.](how_to_examples/output_specific_options/change_default_mapping.md)
    - PyArrow
        - [Add a custom Arrow type for a field.](how_to_examples/output_specific_options/add_custom_pyarrow_type.md)
        - [Change default Arrow types.](how_to_examples/output_specific_options/change_default_pyarrow_type.md)
    - TypeScript
        - [Add a custom type for a field.](how_to_examples/output_specific_options/add_custom_type.md)
        - [Change the default type for date fields.](how_to_examples/output_specific_options/change_default_type.md)

## More Examples

- Simple demo commands.
    - [Simple Elasticsearch Demo](https://github.com/csabanty/pydantic_to/blob/main/src/pydantic_to_demo/cmd/gen_simple_demo_elastic_schemas.py)
    - [Simple PyArrow Demo](https://github.com/csabanty/pydantic_to/blob/main/src/pydantic_to_demo/cmd/gen_simple_demo_pyarrow_schemas.py)
    - [Simple TypeScript Demo](https://github.com/csabanty/pydantic_to/blob/main/src/pydantic_to_demo/cmd/gen_simple_demo_typescript_schemas.py)
- e2e tests / commands demonstrating all built-in type annotations and a custom annotation subclass.
    - [All Annotations Elasticsearch Demo](https://github.com/csabanty/pydantic_to/blob/main/src/pydantic_to_demo/cmd/gen_all_annotations_demo_elastic_schemas.py)
    - [All Annotations PyArrow Demo](https://github.com/csabanty/pydantic_to/blob/main/src/pydantic_to_demo/cmd/gen_all_annotations_demo_pyarrow_schemas.py)
    - [All Annotations TypeScript Demo](https://github.com/csabanty/pydantic_to/blob/main/src/pydantic_to_demo/cmd/gen_all_annotations_demo_typescript_schemas.py)
- e2e tests / commands demonstrating all PtFileConfig customizations (e.g. custom line length, name overrides, field
    supplements, skip flags, default mappings/types, etc.).
    - [All Customizations Elasticsearch Demo](https://github.com/csabanty/pydantic_to/blob/main/src/pydantic_to_demo/cmd/gen_all_customizations_demo_elastic_schemas.py)
    - [All Customizations PyArrow Demo](https://github.com/csabanty/pydantic_to/blob/main/src/pydantic_to_demo/cmd/gen_all_customizations_demo_pyarrow_schemas.py)
    - [All Customizations TypeScript Demo](https://github.com/csabanty/pydantic_to/blob/main/src/pydantic_to_demo/cmd/gen_all_customizations_demo_typescript_schemas.py)
- e2e tests / commands demonstrating ~150 types.
    - [All Types Elasticsearch Demo](https://github.com/csabanty/pydantic_to/blob/main/src/pydantic_to_demo/cmd/gen_all_types_demo_elastic_schemas.py)
    - [All Types PyArrow Demo](https://github.com/csabanty/pydantic_to/blob/main/src/pydantic_to_demo/cmd/gen_all_types_demo_pyarrow_schemas.py)
    - [All Types TypeScript Demo](https://github.com/csabanty/pydantic_to/blob/main/src/pydantic_to_demo/cmd/gen_all_types_demo_typescript_schemas.py)
- e2e tests / commands demonstrating complicated fields types like nested models, unions, self-referential fields, etc.
    - [Excessive Elasticsearch Demo](https://github.com/csabanty/pydantic_to/blob/main/src/pydantic_to_demo/cmd/gen_excessive_demo_elastic_schemas.py)
    - [Excessive PyArrow Demo](https://github.com/csabanty/pydantic_to/blob/main/src/pydantic_to_demo/cmd/gen_excessive_demo_pyarrow_schemas.py)
    - [Excessive TypeScript Demo](https://github.com/csabanty/pydantic_to/blob/main/src/pydantic_to_demo/cmd/gen_excessive_demo_typescript_schemas.py)
