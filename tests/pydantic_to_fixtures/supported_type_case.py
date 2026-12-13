"""Expected classifications and documentation labels for a supported type."""

from __future__ import annotations

import sys
from dataclasses import dataclass

if sys.version_info >= (3, 15):
    from typing import TypeForm
else:
    from typing_extensions import TypeForm


@dataclass(frozen=True, kw_only=True, slots=True)
class SupportedTypeCase:
    """One supported Python/Pydantic type."""

    field_name: str
    is_any: bool = False
    is_bool: bool = False
    is_bytes: bool = False
    is_callable: bool = False
    is_collection: bool = False
    is_complex: bool = False
    is_dataclass: bool = False
    is_date: bool = False
    is_date_like: bool = False
    is_datetime: bool = False
    is_decimal: bool = False
    is_decimal_like: bool = False
    is_dict: bool = False
    is_enum: bool = False
    is_float: bool = False
    is_frozenset: bool = False
    is_int: bool = False
    is_ip_address: bool = False
    is_ip_interface: bool = False
    is_ip_network: bool = False
    is_iterable: bool = False
    is_list: bool = False
    is_list_like: bool = False
    is_literal: bool = False
    is_mapping: bool = False
    is_numeric: bool = False
    is_optional: bool = False
    is_path: bool = False
    is_pydantic: bool = False
    is_secret: bool = False
    is_sequence: bool = False
    is_serialized_str: bool = False
    is_set: bool = False
    is_set_like: bool = False
    is_str: bool = False
    is_type_var: bool = False
    is_typed_dict: bool = False
    is_typing_slop_model: bool = False
    is_union: bool = False
    is_url: bool = False
    label: str
    python_type: TypeForm[object]
    requires_arbitrary: bool = False
    type_name: str | None = None
    unwrapped_type: TypeForm[object]
    unwrapped_type_name: str | None = None
    unwrapped_types: tuple[TypeForm[object], ...]
