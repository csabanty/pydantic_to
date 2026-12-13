"""pydantic_to expected outputs for SupportedTypeCase entries.

When adding a type: extend SUPPORTED_TYPE_CASES / SupportedTypesModel in pydantic_to_fixtures,
then add the matching field_name entry in _PT_SUPPORTED_TYPE_OUTPUTS below. A lockstep test
fails if the two registries diverge.

Dataclass-root coverage uses SUPPORTED_DATACLASS_TYPE_CASES / SupportedTypesDataclass with
matching _PT_SUPPORTED_DATACLASS_TYPE_OUTPUTS entries.
"""

from __future__ import annotations

import sys
from collections import OrderedDict
from collections.abc import Mapping, MutableMapping
from dataclasses import dataclass
from typing import Annotated, Any, Final

from pydantic import BaseModel

if sys.version_info >= (3, 15):
    from typing import TypeForm
else:
    from typing_extensions import TypeForm

from pydantic_to.dtos.internal_dtos import PtType
from pydantic_to.pt_custom_annotations import PtElasticFlattenedDictField
from pydantic_to_fixtures import (
    SUPPORTED_DATACLASS_TYPE_CASES,
    SUPPORTED_TYPE_CASES,
    SupportedScoreMap,
    SupportedTypeCase,
    SupportedTypesDataclass,
    SupportedTypesModel,
    SupportedTypesModelArbitrary,
    SupportedTypesTypedDict,
    require_unique_supported_type_field_names,
)

_OBJECT_DISABLED: Final[dict[str, Any]] = {"enabled": False, "type": "object"}
_TEXT_WITH_KEYWORD: Final[dict[str, Any]] = {
    "fields": {"keyword": {"ignore_above": 256, "type": "keyword"}},
    "type": "text",
}
# Elastic rejects unmarked dict fields; Flattened is the supported conversion shape.
_PT_DICT_VALUE: Final[TypeForm[object]] = TypeForm(
    Annotated[dict[str, int], PtElasticFlattenedDictField]
)
_PT_MAPPING_VALUE: Final[TypeForm[object]] = TypeForm(
    Annotated[Mapping[str, int], PtElasticFlattenedDictField]
)
_PT_MUTABLE_MAPPING: Final[TypeForm[object]] = TypeForm(
    Annotated[MutableMapping[str, int], PtElasticFlattenedDictField]
)
_PT_NESTED_DICT_LIST: Final[TypeForm[object]] = TypeForm(
    list[list[Annotated[dict[str, list[int]], PtElasticFlattenedDictField]]]
)
_PT_ORDERED_DICT: Final[TypeForm[object]] = TypeForm(
    Annotated[OrderedDict[str, int], PtElasticFlattenedDictField]
)


@dataclass(frozen=True, kw_only=True, slots=True)
class PtSupportedTypeOutput:
    """Output format and PtType expectations for one SupportedTypeCase."""

    constants_name: str
    elastic_mapping: Mapping[str, Any]
    pt_type: PtType
    pyarrow_type: str
    typescript_type: str
    # When set, used as PtSupportedTypeCase.python_type (e.g. Annotated dict for elastic).
    python_type_override: TypeForm[object] | None = None


# Keyed by SupportedTypeCase.field_name; must cover every SUPPORTED_TYPE_CASES entry.
_PT_SUPPORTED_TYPE_OUTPUTS: Final[Mapping[str, PtSupportedTypeOutput]] = {
    "amqp_dsn": PtSupportedTypeOutput(
        constants_name="AMQP_DSN",
        elastic_mapping={"ignore_above": 8191, "type": "keyword"},
        pt_type=PtType.URL,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "any_http_url": PtSupportedTypeOutput(
        constants_name="ANY_HTTP_URL",
        elastic_mapping={"ignore_above": 8191, "type": "keyword"},
        pt_type=PtType.URL,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "any_url": PtSupportedTypeOutput(
        constants_name="ANY_URL",
        elastic_mapping={"ignore_above": 8191, "type": "keyword"},
        pt_type=PtType.URL,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "any_value": PtSupportedTypeOutput(
        constants_name="ANY_VALUE",
        elastic_mapping=_OBJECT_DISABLED,
        pt_type=PtType.ANY,
        pyarrow_type="pa.null()",
        typescript_type="unknown",
    ),
    "any_websocket_url": PtSupportedTypeOutput(
        constants_name="ANY_WEBSOCKET_URL",
        elastic_mapping={"ignore_above": 8191, "type": "keyword"},
        pt_type=PtType.URL,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "aware_datetime": PtSupportedTypeOutput(
        constants_name="AWARE_DATETIME",
        elastic_mapping={"type": "date"},
        pt_type=PtType.DATETIME,
        pyarrow_type="pa.timestamp('us')",
        typescript_type="string",
    ),
    "base64_bytes": PtSupportedTypeOutput(
        constants_name="BASE64_BYTES",
        elastic_mapping={"ignore_above": 8191, "type": "keyword"},
        pt_type=PtType.BYTES,
        pyarrow_type="pa.binary()",
        typescript_type="string",
    ),
    "base64_str": PtSupportedTypeOutput(
        constants_name="BASE64_STR",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "base64_url_bytes": PtSupportedTypeOutput(
        constants_name="BASE64_URL_BYTES",
        elastic_mapping={"ignore_above": 8191, "type": "keyword"},
        pt_type=PtType.BYTES,
        pyarrow_type="pa.binary()",
        typescript_type="string",
    ),
    "base64_url_str": PtSupportedTypeOutput(
        constants_name="BASE64_URL_STR",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "base_model": PtSupportedTypeOutput(
        constants_name="BASE_MODEL",
        elastic_mapping={"type": "object", "properties": {}},
        pt_type=PtType.PYDANTIC_MODEL,
        pyarrow_type="pa.struct(list(SUPPORTED_NESTED_MODEL_PYARROW_SCHEMAS))",
        typescript_type="SupportedNestedModel",
    ),
    "bool_value": PtSupportedTypeOutput(
        constants_name="BOOL_VALUE",
        elastic_mapping={"type": "boolean"},
        pt_type=PtType.BOOL,
        pyarrow_type="pa.bool_()",
        typescript_type="boolean",
    ),
    "byte_size": PtSupportedTypeOutput(
        constants_name="BYTE_SIZE",
        elastic_mapping={"type": "long"},
        pt_type=PtType.INT,
        pyarrow_type="pa.int64()",
        typescript_type="number",
    ),
    "bytes_value": PtSupportedTypeOutput(
        constants_name="BYTES_VALUE",
        elastic_mapping={"ignore_above": 8191, "type": "keyword"},
        pt_type=PtType.BYTES,
        pyarrow_type="pa.binary()",
        typescript_type="string",
    ),
    "callable_value": PtSupportedTypeOutput(
        constants_name="CALLABLE_VALUE",
        elastic_mapping=_OBJECT_DISABLED,
        pt_type=PtType.CALLABLE,
        pyarrow_type="pa.null()",
        typescript_type="unknown",
    ),
    "clickhouse_dsn": PtSupportedTypeOutput(
        constants_name="CLICKHOUSE_DSN",
        elastic_mapping={"ignore_above": 8191, "type": "keyword"},
        pt_type=PtType.URL,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "cockroach_dsn": PtSupportedTypeOutput(
        constants_name="COCKROACH_DSN",
        elastic_mapping={"ignore_above": 8191, "type": "keyword"},
        pt_type=PtType.URL,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "complex_value": PtSupportedTypeOutput(
        constants_name="COMPLEX_VALUE",
        elastic_mapping={"type": "keyword"},
        pt_type=PtType.COMPLEX,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "computed_int": PtSupportedTypeOutput(
        constants_name="COMPUTED_INT",
        elastic_mapping={"type": "long"},
        pt_type=PtType.INT,
        pyarrow_type="pa.int64()",
        typescript_type="number",
    ),
    "computed_str": PtSupportedTypeOutput(
        constants_name="COMPUTED_STR",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "conbytes_value": PtSupportedTypeOutput(
        constants_name="CONBYTES_VALUE",
        elastic_mapping={"ignore_above": 8191, "type": "keyword"},
        pt_type=PtType.BYTES,
        pyarrow_type="pa.binary()",
        typescript_type="string",
    ),
    "condate_value": PtSupportedTypeOutput(
        constants_name="CONDATE_VALUE",
        elastic_mapping={"type": "date"},
        pt_type=PtType.DATE,
        pyarrow_type="pa.date32()",
        typescript_type="string",
    ),
    "condecimal_value": PtSupportedTypeOutput(
        constants_name="CONDECIMAL_VALUE",
        elastic_mapping={"type": "keyword"},
        pt_type=PtType.DECIMAL,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "confloat_value": PtSupportedTypeOutput(
        constants_name="CONFLOAT_VALUE",
        elastic_mapping={"type": "double"},
        pt_type=PtType.FLOAT,
        pyarrow_type="pa.float64()",
        typescript_type="number",
    ),
    "confrozenset_value": PtSupportedTypeOutput(
        constants_name="CONFROZENSET_VALUE",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.SET,
        pyarrow_type="pa.list_(pa.field('item', pa.string(), nullable=False))",
        typescript_type="string[]",
    ),
    "conint_value": PtSupportedTypeOutput(
        constants_name="CONINT_VALUE",
        elastic_mapping={"type": "long"},
        pt_type=PtType.INT,
        pyarrow_type="pa.int64()",
        typescript_type="number",
    ),
    "conlist_value": PtSupportedTypeOutput(
        constants_name="CONLIST_VALUE",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.LIST,
        pyarrow_type="pa.list_(pa.field('item', pa.string(), nullable=False))",
        typescript_type="string[]",
    ),
    "conset_value": PtSupportedTypeOutput(
        constants_name="CONSET_VALUE",
        elastic_mapping={"type": "long"},
        pt_type=PtType.SET,
        pyarrow_type="pa.list_(pa.field('item', pa.int64(), nullable=False))",
        typescript_type="number[]",
    ),
    "constr_value": PtSupportedTypeOutput(
        constants_name="CONSTR_VALUE",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "custom_class": PtSupportedTypeOutput(
        constants_name="CUSTOM_CLASS",
        elastic_mapping=_OBJECT_DISABLED,
        pt_type=PtType.CUSTOM_OBJECT,
        pyarrow_type="pa.null()",
        typescript_type="unknown",
    ),
    "custom_generic": PtSupportedTypeOutput(
        constants_name="CUSTOM_GENERIC",
        elastic_mapping=_OBJECT_DISABLED,
        pt_type=PtType.CUSTOM_OBJECT,
        pyarrow_type="pa.null()",
        typescript_type="unknown",
    ),
    "date_value": PtSupportedTypeOutput(
        constants_name="DATE_VALUE",
        elastic_mapping={"type": "date"},
        pt_type=PtType.DATE,
        pyarrow_type="pa.date32()",
        typescript_type="string",
    ),
    "datetime_value": PtSupportedTypeOutput(
        constants_name="DATETIME_VALUE",
        elastic_mapping={"type": "date"},
        pt_type=PtType.DATETIME,
        pyarrow_type="pa.timestamp('us')",
        typescript_type="string",
    ),
    "decimal_value": PtSupportedTypeOutput(
        constants_name="DECIMAL_VALUE",
        elastic_mapping={"type": "keyword"},
        pt_type=PtType.DECIMAL,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "deque_value": PtSupportedTypeOutput(
        constants_name="DEQUE_VALUE",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.LIST,
        pyarrow_type="pa.list_(pa.field('item', pa.string(), nullable=False))",
        typescript_type="string[]",
    ),
    "dict_value": PtSupportedTypeOutput(
        constants_name="DICT_VALUE",
        elastic_mapping={"type": "flattened"},
        pt_type=PtType.DICT,
        pyarrow_type="pa.map_(pa.string(), cast('Any', pa.field('value', pa.int64(), nullable=False)))",
        typescript_type="Record<string, number>",
        python_type_override=_PT_DICT_VALUE,
    ),
    "directory_path": PtSupportedTypeOutput(
        constants_name="DIRECTORY_PATH",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "discriminated_union": PtSupportedTypeOutput(
        constants_name="DISCRIMINATED_UNION",
        elastic_mapping={"type": "object", "properties": {}},
        pt_type=PtType.CUSTOM_OBJECT,
        pyarrow_type="pa.dense_union([pa.field('member_0', pa.struct(list(SUPPORTED_CAT_VARIANT_PYARROW_SCHEMAS))), pa.field('member_1', pa.struct(list(SUPPORTED_DOG_VARIANT_PYARROW_SCHEMAS)))])",
        typescript_type="SupportedCatVariant | SupportedDogVariant",
    ),
    "encoded_bytes": PtSupportedTypeOutput(
        constants_name="ENCODED_BYTES",
        elastic_mapping={"ignore_above": 8191, "type": "keyword"},
        pt_type=PtType.BYTES,
        pyarrow_type="pa.binary()",
        typescript_type="string",
    ),
    "encoded_str": PtSupportedTypeOutput(
        constants_name="ENCODED_STR",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "enum_value": PtSupportedTypeOutput(
        constants_name="ENUM_VALUE",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.ENUM,
        pyarrow_type="pa.string()",
        typescript_type="'active' | 'closed'",
    ),
    "file_path": PtSupportedTypeOutput(
        constants_name="FILE_PATH",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "file_url": PtSupportedTypeOutput(
        constants_name="FILE_URL",
        elastic_mapping={"ignore_above": 8191, "type": "keyword"},
        pt_type=PtType.URL,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "finite_float": PtSupportedTypeOutput(
        constants_name="FINITE_FLOAT",
        elastic_mapping={"type": "double"},
        pt_type=PtType.FLOAT,
        pyarrow_type="pa.float64()",
        typescript_type="number",
    ),
    "flag_value": PtSupportedTypeOutput(
        constants_name="FLAG_VALUE",
        elastic_mapping={"type": "long"},
        pt_type=PtType.ENUM,
        pyarrow_type="pa.int64()",
        typescript_type="1 | 2",
    ),
    "float_value": PtSupportedTypeOutput(
        constants_name="FLOAT_VALUE",
        elastic_mapping={"type": "double"},
        pt_type=PtType.FLOAT,
        pyarrow_type="pa.float64()",
        typescript_type="number",
    ),
    "fraction_value": PtSupportedTypeOutput(
        constants_name="FRACTION_VALUE",
        elastic_mapping={"type": "keyword"},
        pt_type=PtType.FRACTION,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "frozenset_value": PtSupportedTypeOutput(
        constants_name="FROZENSET_VALUE",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.SET,
        pyarrow_type="pa.list_(pa.field('item', pa.string(), nullable=False))",
        typescript_type="string[]",
    ),
    "ftp_url": PtSupportedTypeOutput(
        constants_name="FTP_URL",
        elastic_mapping={"ignore_above": 8191, "type": "keyword"},
        pt_type=PtType.URL,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "future_date": PtSupportedTypeOutput(
        constants_name="FUTURE_DATE",
        elastic_mapping={"type": "date"},
        pt_type=PtType.DATE,
        pyarrow_type="pa.date32()",
        typescript_type="string",
    ),
    "future_datetime": PtSupportedTypeOutput(
        constants_name="FUTURE_DATETIME",
        elastic_mapping={"type": "date"},
        pt_type=PtType.DATETIME,
        pyarrow_type="pa.timestamp('us')",
        typescript_type="string",
    ),
    "generic_model": PtSupportedTypeOutput(
        constants_name="GENERIC_MODEL",
        elastic_mapping={"type": "object", "properties": {}},
        pt_type=PtType.PYDANTIC_MODEL,
        pyarrow_type="pa.struct(list(SUPPORTED_GENERIC_MODEL_STR_PYARROW_SCHEMAS))",
        typescript_type="SupportedGenericModel[str]",
    ),
    "hashable_value": PtSupportedTypeOutput(
        constants_name="HASHABLE_VALUE",
        elastic_mapping=_OBJECT_DISABLED,
        pt_type=PtType.CUSTOM_OBJECT,
        pyarrow_type="pa.null()",
        typescript_type="unknown",
    ),
    "http_url": PtSupportedTypeOutput(
        constants_name="HTTP_URL",
        elastic_mapping={"ignore_above": 8191, "type": "keyword"},
        pt_type=PtType.URL,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "import_string": PtSupportedTypeOutput(
        constants_name="IMPORT_STRING",
        elastic_mapping=_OBJECT_DISABLED,
        pt_type=PtType.ANY,
        pyarrow_type="pa.null()",
        typescript_type="unknown",
    ),
    "int_enum": PtSupportedTypeOutput(
        constants_name="INT_ENUM",
        elastic_mapping={"type": "long"},
        pt_type=PtType.ENUM,
        pyarrow_type="pa.int64()",
        typescript_type="1 | 2",
    ),
    "int_flag": PtSupportedTypeOutput(
        constants_name="INT_FLAG",
        elastic_mapping={"type": "long"},
        pt_type=PtType.ENUM,
        pyarrow_type="pa.int64()",
        typescript_type="1 | 2",
    ),
    "int_value": PtSupportedTypeOutput(
        constants_name="INT_VALUE",
        elastic_mapping={"type": "long"},
        pt_type=PtType.INT,
        pyarrow_type="pa.int64()",
        typescript_type="number",
    ),
    "ipv4_address": PtSupportedTypeOutput(
        constants_name="IPV4_ADDRESS",
        elastic_mapping={"type": "ip"},
        pt_type=PtType.IP,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "ipv4_interface": PtSupportedTypeOutput(
        constants_name="IPV4_INTERFACE",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR_SERIALIZED,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "ipv4_network": PtSupportedTypeOutput(
        constants_name="IPV4_NETWORK",
        elastic_mapping={"type": "ip_range"},
        pt_type=PtType.IP_RANGE,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "ipv6_address": PtSupportedTypeOutput(
        constants_name="IPV6_ADDRESS",
        elastic_mapping={"type": "ip"},
        pt_type=PtType.IP,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "ipv6_interface": PtSupportedTypeOutput(
        constants_name="IPV6_INTERFACE",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR_SERIALIZED,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "ipv6_network": PtSupportedTypeOutput(
        constants_name="IPV6_NETWORK",
        elastic_mapping={"type": "ip_range"},
        pt_type=PtType.IP_RANGE,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "ipv_any_address": PtSupportedTypeOutput(
        constants_name="IPV_ANY_ADDRESS",
        elastic_mapping={"type": "ip"},
        pt_type=PtType.IP,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "ipv_any_interface": PtSupportedTypeOutput(
        constants_name="IPV_ANY_INTERFACE",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR_SERIALIZED,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "ipv_any_network": PtSupportedTypeOutput(
        constants_name="IPV_ANY_NETWORK",
        elastic_mapping={"type": "ip_range"},
        pt_type=PtType.IP_RANGE,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "iterable_value": PtSupportedTypeOutput(
        constants_name="ITERABLE_VALUE",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.LIST,
        pyarrow_type="pa.list_(pa.field('item', pa.string(), nullable=False))",
        typescript_type="string[]",
    ),
    "json_typed": PtSupportedTypeOutput(
        constants_name="JSON_TYPED",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "kafka_dsn": PtSupportedTypeOutput(
        constants_name="KAFKA_DSN",
        elastic_mapping={"ignore_above": 8191, "type": "keyword"},
        pt_type=PtType.URL,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "list_value": PtSupportedTypeOutput(
        constants_name="LIST_VALUE",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.LIST,
        pyarrow_type="pa.list_(pa.field('item', pa.string(), nullable=False))",
        typescript_type="string[]",
    ),
    "literal_value": PtSupportedTypeOutput(
        constants_name="LITERAL_VALUE",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.LITERAL,
        pyarrow_type="pa.string()",
        typescript_type="'active' | 'closed'",
    ),
    "mapping_value": PtSupportedTypeOutput(
        constants_name="MAPPING_VALUE",
        elastic_mapping={"type": "flattened"},
        pt_type=PtType.DICT,
        pyarrow_type="pa.map_(pa.string(), cast('Any', pa.field('value', pa.int64(), nullable=False)))",
        typescript_type="Record<string, number>",
        python_type_override=_PT_MAPPING_VALUE,
    ),
    "mariadb_dsn": PtSupportedTypeOutput(
        constants_name="MARIADB_DSN",
        elastic_mapping={"ignore_above": 8191, "type": "keyword"},
        pt_type=PtType.URL,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "mongo_dsn": PtSupportedTypeOutput(
        constants_name="MONGO_DSN",
        elastic_mapping={"ignore_above": 8191, "type": "keyword"},
        pt_type=PtType.URL,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "mutable_mapping": PtSupportedTypeOutput(
        constants_name="MUTABLE_MAPPING",
        elastic_mapping={"type": "flattened"},
        pt_type=PtType.DICT,
        pyarrow_type="pa.map_(pa.string(), cast('Any', pa.field('value', pa.int64(), nullable=False)))",
        typescript_type="Record<string, number>",
        python_type_override=_PT_MUTABLE_MAPPING,
    ),
    "mutable_sequence": PtSupportedTypeOutput(
        constants_name="MUTABLE_SEQUENCE",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.LIST,
        pyarrow_type="pa.list_(pa.field('item', pa.string(), nullable=False))",
        typescript_type="string[]",
    ),
    "mysql_dsn": PtSupportedTypeOutput(
        constants_name="MYSQL_DSN",
        elastic_mapping={"ignore_above": 8191, "type": "keyword"},
        pt_type=PtType.URL,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "naive_datetime": PtSupportedTypeOutput(
        constants_name="NAIVE_DATETIME",
        elastic_mapping={"type": "date"},
        pt_type=PtType.DATETIME,
        pyarrow_type="pa.timestamp('us')",
        typescript_type="string",
    ),
    "named_tuple": PtSupportedTypeOutput(
        constants_name="NAMED_TUPLE",
        elastic_mapping=_OBJECT_DISABLED,
        pt_type=PtType.CUSTOM_OBJECT,
        pyarrow_type="pa.null()",
        typescript_type="unknown",
    ),
    "nats_dsn": PtSupportedTypeOutput(
        constants_name="NATS_DSN",
        elastic_mapping={"ignore_above": 8191, "type": "keyword"},
        pt_type=PtType.URL,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "negative_float": PtSupportedTypeOutput(
        constants_name="NEGATIVE_FLOAT",
        elastic_mapping={"type": "double"},
        pt_type=PtType.FLOAT,
        pyarrow_type="pa.float64()",
        typescript_type="number",
    ),
    "negative_int": PtSupportedTypeOutput(
        constants_name="NEGATIVE_INT",
        elastic_mapping={"type": "long"},
        pt_type=PtType.INT,
        pyarrow_type="pa.int64()",
        typescript_type="number",
    ),
    "nested_dict_list": PtSupportedTypeOutput(
        constants_name="NESTED_DICT_LIST",
        elastic_mapping={"type": "flattened"},
        pt_type=PtType.LIST,
        pyarrow_type="pa.list_(pa.field('item', pa.list_(pa.field('item', pa.map_(pa.string(), cast('Any', pa.field('value', pa.list_(pa.field('item', pa.int64(), nullable=False)), nullable=False))), nullable=False)), nullable=False))",
        typescript_type="Record<string, number[]>[][]",
        python_type_override=_PT_NESTED_DICT_LIST,
    ),
    "new_path": PtSupportedTypeOutput(
        constants_name="NEW_PATH",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "new_type": PtSupportedTypeOutput(
        constants_name="NEW_TYPE",
        elastic_mapping={"type": "long"},
        pt_type=PtType.INT,
        pyarrow_type="pa.int64()",
        typescript_type="number",
    ),
    "non_negative_float": PtSupportedTypeOutput(
        constants_name="NON_NEGATIVE_FLOAT",
        elastic_mapping={"type": "double"},
        pt_type=PtType.FLOAT,
        pyarrow_type="pa.float64()",
        typescript_type="number",
    ),
    "non_negative_int": PtSupportedTypeOutput(
        constants_name="NON_NEGATIVE_INT",
        elastic_mapping={"type": "long"},
        pt_type=PtType.INT,
        pyarrow_type="pa.int64()",
        typescript_type="number",
    ),
    "non_positive_float": PtSupportedTypeOutput(
        constants_name="NON_POSITIVE_FLOAT",
        elastic_mapping={"type": "double"},
        pt_type=PtType.FLOAT,
        pyarrow_type="pa.float64()",
        typescript_type="number",
    ),
    "non_positive_int": PtSupportedTypeOutput(
        constants_name="NON_POSITIVE_INT",
        elastic_mapping={"type": "long"},
        pt_type=PtType.INT,
        pyarrow_type="pa.int64()",
        typescript_type="number",
    ),
    "none_value": PtSupportedTypeOutput(
        constants_name="NONE_VALUE",
        elastic_mapping=_OBJECT_DISABLED,
        pt_type=PtType.NONE,
        pyarrow_type="pa.null()",
        typescript_type="null",
    ),
    "optional_int": PtSupportedTypeOutput(
        constants_name="OPTIONAL_INT",
        elastic_mapping={"type": "long"},
        pt_type=PtType.INT,
        pyarrow_type="pa.int64()",
        typescript_type="number",
    ),
    "ordered_dict": PtSupportedTypeOutput(
        constants_name="ORDERED_DICT",
        elastic_mapping={"type": "flattened"},
        pt_type=PtType.DICT,
        pyarrow_type="pa.map_(pa.string(), cast('Any', pa.field('value', pa.int64(), nullable=False)))",
        typescript_type="Record<string, number>",
        python_type_override=_PT_ORDERED_DICT,
    ),
    "past_date": PtSupportedTypeOutput(
        constants_name="PAST_DATE",
        elastic_mapping={"type": "date"},
        pt_type=PtType.DATE,
        pyarrow_type="pa.date32()",
        typescript_type="string",
    ),
    "past_datetime": PtSupportedTypeOutput(
        constants_name="PAST_DATETIME",
        elastic_mapping={"type": "date"},
        pt_type=PtType.DATETIME,
        pyarrow_type="pa.timestamp('us')",
        typescript_type="string",
    ),
    "path_like": PtSupportedTypeOutput(
        constants_name="PATH_LIKE",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "path_value": PtSupportedTypeOutput(
        constants_name="PATH_VALUE",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "pattern_value": PtSupportedTypeOutput(
        constants_name="PATTERN_VALUE",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR_SERIALIZED,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "payment_card_number": PtSupportedTypeOutput(
        constants_name="PAYMENT_CARD_NUMBER",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "positive_float": PtSupportedTypeOutput(
        constants_name="POSITIVE_FLOAT",
        elastic_mapping={"type": "double"},
        pt_type=PtType.FLOAT,
        pyarrow_type="pa.float64()",
        typescript_type="number",
    ),
    "positive_int": PtSupportedTypeOutput(
        constants_name="POSITIVE_INT",
        elastic_mapping={"type": "long"},
        pt_type=PtType.INT,
        pyarrow_type="pa.int64()",
        typescript_type="number",
    ),
    "postgres_dsn": PtSupportedTypeOutput(
        constants_name="POSTGRES_DSN",
        elastic_mapping={"ignore_above": 8191, "type": "keyword"},
        pt_type=PtType.URL,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "pure_path": PtSupportedTypeOutput(
        constants_name="PURE_PATH",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "pydantic_dataclass": PtSupportedTypeOutput(
        constants_name="PYDANTIC_DATACLASS",
        elastic_mapping={"type": "object", "properties": {}},
        pt_type=PtType.DATACLASS,
        pyarrow_type="pa.struct(list(SUPPORTED_PYDANTIC_DATACLASS_PYARROW_SCHEMAS))",
        typescript_type="SupportedPydanticDataclass",
    ),
    "redis_dsn": PtSupportedTypeOutput(
        constants_name="REDIS_DSN",
        elastic_mapping={"ignore_above": 8191, "type": "keyword"},
        pt_type=PtType.URL,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "root_model": PtSupportedTypeOutput(
        constants_name="ROOT_MODEL",
        elastic_mapping=_OBJECT_DISABLED,
        pt_type=PtType.CUSTOM_OBJECT,
        pyarrow_type="pa.null()",
        typescript_type="unknown",
    ),
    "secret_bytes": PtSupportedTypeOutput(
        constants_name="SECRET_BYTES",
        elastic_mapping={"doc_values": False, "index": False, "type": "keyword"},
        pt_type=PtType.STR_SECRET,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "secret_generic": PtSupportedTypeOutput(
        constants_name="SECRET_GENERIC",
        elastic_mapping={"doc_values": False, "index": False, "type": "keyword"},
        pt_type=PtType.STR_SECRET,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "secret_str": PtSupportedTypeOutput(
        constants_name="SECRET_STR",
        elastic_mapping={"doc_values": False, "index": False, "type": "keyword"},
        pt_type=PtType.STR_SECRET,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "self_model": PtSupportedTypeOutput(
        constants_name="SELF_MODEL",
        elastic_mapping={"type": "object", "properties": {}},
        pt_type=PtType.PYDANTIC_MODEL,
        pyarrow_type="pa.struct(list(SUPPORTED_SELF_MODEL_PYARROW_SCHEMAS))",
        typescript_type="SupportedSelfModel",
    ),
    "sequence_value": PtSupportedTypeOutput(
        constants_name="SEQUENCE_VALUE",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.LIST,
        pyarrow_type="pa.list_(pa.field('item', pa.string(), nullable=False))",
        typescript_type="string[]",
    ),
    "set_value": PtSupportedTypeOutput(
        constants_name="SET_VALUE",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.SET,
        pyarrow_type="pa.list_(pa.field('item', pa.string(), nullable=False))",
        typescript_type="string[]",
    ),
    "snowflake_dsn": PtSupportedTypeOutput(
        constants_name="SNOWFLAKE_DSN",
        elastic_mapping={"ignore_above": 8191, "type": "keyword"},
        pt_type=PtType.URL,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "socket_path": PtSupportedTypeOutput(
        constants_name="SOCKET_PATH",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "std_dataclass": PtSupportedTypeOutput(
        constants_name="STD_DATACLASS",
        elastic_mapping={"type": "object", "properties": {}},
        pt_type=PtType.DATACLASS,
        pyarrow_type="pa.struct(list(SUPPORTED_STD_DATACLASS_PYARROW_SCHEMAS))",
        typescript_type="SupportedStdDataclass",
    ),
    "str_enum": PtSupportedTypeOutput(
        constants_name="STR_ENUM",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.ENUM,
        pyarrow_type="pa.string()",
        typescript_type="'active' | 'closed'",
    ),
    "str_value": PtSupportedTypeOutput(
        constants_name="STR_VALUE",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "strict_bool": PtSupportedTypeOutput(
        constants_name="STRICT_BOOL",
        elastic_mapping={"type": "boolean"},
        pt_type=PtType.BOOL,
        pyarrow_type="pa.bool_()",
        typescript_type="boolean",
    ),
    "strict_bytes": PtSupportedTypeOutput(
        constants_name="STRICT_BYTES",
        elastic_mapping={"ignore_above": 8191, "type": "keyword"},
        pt_type=PtType.BYTES,
        pyarrow_type="pa.binary()",
        typescript_type="string",
    ),
    "strict_float": PtSupportedTypeOutput(
        constants_name="STRICT_FLOAT",
        elastic_mapping={"type": "double"},
        pt_type=PtType.FLOAT,
        pyarrow_type="pa.float64()",
        typescript_type="number",
    ),
    "strict_int": PtSupportedTypeOutput(
        constants_name="STRICT_INT",
        elastic_mapping={"type": "long"},
        pt_type=PtType.INT,
        pyarrow_type="pa.int64()",
        typescript_type="number",
    ),
    "strict_str": PtSupportedTypeOutput(
        constants_name="STRICT_STR",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "time_value": PtSupportedTypeOutput(
        constants_name="TIME_VALUE",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR_SERIALIZED,
        pyarrow_type="pa.time64('us')",
        typescript_type="string",
    ),
    "timedelta_value": PtSupportedTypeOutput(
        constants_name="TIMEDELTA_VALUE",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR_SERIALIZED,
        pyarrow_type="pa.duration('us')",
        typescript_type="string",
    ),
    "tuple_heterogeneous": PtSupportedTypeOutput(
        constants_name="TUPLE_HETEROGENEOUS",
        elastic_mapping=_OBJECT_DISABLED,
        pt_type=PtType.CUSTOM_OBJECT,
        pyarrow_type="pa.null()",
        typescript_type="unknown",
    ),
    "tuple_homogeneous": PtSupportedTypeOutput(
        constants_name="TUPLE_HOMOGENEOUS",
        elastic_mapping=_OBJECT_DISABLED,
        pt_type=PtType.CUSTOM_OBJECT,
        pyarrow_type="pa.null()",
        typescript_type="unknown",
    ),
    "type_alias_mapping": PtSupportedTypeOutput(
        constants_name="TYPE_ALIAS_MAPPING",
        elastic_mapping={"type": "flattened"},
        pt_type=PtType.DICT,
        python_type_override=Annotated[SupportedScoreMap, PtElasticFlattenedDictField],
        pyarrow_type="pa.map_(pa.string(), cast('Any', pa.field('value', pa.float64(), nullable=False)))",
        typescript_type="Record<string, number>",
    ),
    "type_alias_str": PtSupportedTypeOutput(
        constants_name="TYPE_ALIAS_STR",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "type_value": PtSupportedTypeOutput(
        constants_name="TYPE_VALUE",
        elastic_mapping=_OBJECT_DISABLED,
        pt_type=PtType.CUSTOM_OBJECT,
        pyarrow_type="pa.null()",
        typescript_type="unknown",
    ),
    "type_var": PtSupportedTypeOutput(
        constants_name="TYPE_VAR",
        elastic_mapping=_OBJECT_DISABLED,
        pt_type=PtType.CUSTOM_OBJECT,
        pyarrow_type="pa.null()",
        typescript_type="unknown",
    ),
    "typed_dict": PtSupportedTypeOutput(
        constants_name="TYPED_DICT",
        elastic_mapping={"type": "object", "properties": {}},
        pt_type=PtType.TYPED_DICT,
        pyarrow_type="pa.struct(list(SUPPORTED_EXAMPLE_TYPED_DICT_PYARROW_SCHEMAS))",
        typescript_type="SupportedExampleTypedDict",
    ),
    "typed_dict_annotated": PtSupportedTypeOutput(
        constants_name="TYPED_DICT_ANNOTATED",
        elastic_mapping={"type": "object", "properties": {}},
        pt_type=PtType.TYPED_DICT,
        pyarrow_type="pa.struct(list(SUPPORTED_EXAMPLE_TYPED_DICT_PYARROW_SCHEMAS))",
        typescript_type="SupportedExampleTypedDict",
    ),
    "typed_dict_inherited": PtSupportedTypeOutput(
        constants_name="TYPED_DICT_INHERITED",
        elastic_mapping={"type": "object", "properties": {}},
        pt_type=PtType.TYPED_DICT,
        pyarrow_type="pa.struct(list(SUPPORTED_INHERITED_TYPED_DICT_PYARROW_SCHEMAS))",
        typescript_type="SupportedInheritedTypedDict",
    ),
    "typed_dict_list": PtSupportedTypeOutput(
        constants_name="TYPED_DICT_LIST",
        elastic_mapping={"type": "nested", "properties": {}},
        pt_type=PtType.LIST,
        pyarrow_type="pa.list_(pa.field('item', pa.struct(list(SUPPORTED_EXAMPLE_TYPED_DICT_PYARROW_SCHEMAS)), nullable=False))",
        typescript_type="SupportedExampleTypedDict[]",
    ),
    "typed_dict_optional": PtSupportedTypeOutput(
        constants_name="TYPED_DICT_OPTIONAL",
        elastic_mapping={"type": "object", "properties": {}},
        pt_type=PtType.TYPED_DICT,
        pyarrow_type="pa.struct(list(SUPPORTED_EXAMPLE_TYPED_DICT_OPTIONAL_PYARROW_SCHEMAS))",
        typescript_type="SupportedExampleTypedDictOptional",
    ),
    "union_any": PtSupportedTypeOutput(
        constants_name="UNION_ANY",
        elastic_mapping=_OBJECT_DISABLED,
        pt_type=PtType.ANY,
        pyarrow_type="pa.dense_union([pa.field('member_0', pa.null()), pa.field('member_1', pa.int64())])",
        typescript_type="unknown",
    ),
    "union_bool_int": PtSupportedTypeOutput(
        constants_name="UNION_BOOL_INT",
        elastic_mapping={"type": "long"},
        pt_type=PtType.INT,
        pyarrow_type="pa.dense_union([pa.field('member_0', pa.bool_()), pa.field('member_1', pa.int64())])",
        typescript_type="number",
    ),
    "union_date_datetime": PtSupportedTypeOutput(
        constants_name="UNION_DATE_DATETIME",
        elastic_mapping={"type": "date"},
        pt_type=PtType.DATETIME,
        pyarrow_type="pa.dense_union([pa.field('member_0', pa.date32()), pa.field('member_1', pa.timestamp('us'))])",
        typescript_type="string",
    ),
    "union_enum_int": PtSupportedTypeOutput(
        constants_name="UNION_ENUM_INT",
        elastic_mapping={"type": "long"},
        pt_type=PtType.INT,
        pyarrow_type="pa.int64()",
        typescript_type="number",
    ),
    "union_float_int": PtSupportedTypeOutput(
        constants_name="UNION_FLOAT_INT",
        elastic_mapping={"type": "double"},
        pt_type=PtType.FLOAT,
        pyarrow_type="pa.dense_union([pa.field('member_0', pa.float64()), pa.field('member_1', pa.int64())])",
        typescript_type="number",
    ),
    "union_list": PtSupportedTypeOutput(
        constants_name="UNION_LIST",
        elastic_mapping=_OBJECT_DISABLED,
        pt_type=PtType.CUSTOM_OBJECT,
        pyarrow_type="pa.dense_union([pa.field('member_0', pa.list_(pa.field('item', pa.int64(), nullable=False))), pa.field('member_1', pa.list_(pa.field('item', pa.string(), nullable=False)))])",
        typescript_type="unknown",
    ),
    "union_literal_int": PtSupportedTypeOutput(
        constants_name="UNION_LITERAL_INT",
        elastic_mapping={"type": "long"},
        pt_type=PtType.INT,
        pyarrow_type="pa.int64()",
        typescript_type="number",
    ),
    "union_models": PtSupportedTypeOutput(
        constants_name="UNION_MODELS",
        elastic_mapping={"type": "object", "properties": {}},
        pt_type=PtType.CUSTOM_OBJECT,
        pyarrow_type="pa.dense_union([pa.field('member_0', pa.struct(list(SUPPORTED_NESTED_MODEL_PYARROW_SCHEMAS))), pa.field('member_1', pa.struct(list(SUPPORTED_STD_DATACLASS_PYARROW_SCHEMAS)))])",
        typescript_type="SupportedNestedModel | SupportedStdDataclass",
    ),
    "union_optional": PtSupportedTypeOutput(
        constants_name="UNION_OPTIONAL",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR,
        pyarrow_type="pa.dense_union([pa.field('member_0', pa.int64()), pa.field('member_1', pa.string())])",
        typescript_type="string",
    ),
    "union_secret": PtSupportedTypeOutput(
        constants_name="UNION_SECRET",
        elastic_mapping={"doc_values": False, "index": False, "type": "keyword"},
        pt_type=PtType.STR_SECRET,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "union_value": PtSupportedTypeOutput(
        constants_name="UNION_VALUE",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR,
        pyarrow_type="pa.dense_union([pa.field('member_0', pa.int64()), pa.field('member_1', pa.string())])",
        typescript_type="string",
    ),
    "union_wrapped": PtSupportedTypeOutput(
        constants_name="UNION_WRAPPED",
        elastic_mapping={"type": "double"},
        pt_type=PtType.FLOAT,
        pyarrow_type="pa.dense_union([pa.field('member_0', pa.int64()), pa.field('member_1', pa.float64())])",
        typescript_type="number",
    ),
    "uuid1": PtSupportedTypeOutput(
        constants_name="UUID1",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR_SERIALIZED,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "uuid3": PtSupportedTypeOutput(
        constants_name="UUID3",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR_SERIALIZED,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "uuid4": PtSupportedTypeOutput(
        constants_name="UUID4",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR_SERIALIZED,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "uuid5": PtSupportedTypeOutput(
        constants_name="UUID5",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR_SERIALIZED,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "uuid6": PtSupportedTypeOutput(
        constants_name="UUID6",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR_SERIALIZED,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "uuid7": PtSupportedTypeOutput(
        constants_name="UUID7",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR_SERIALIZED,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "uuid8": PtSupportedTypeOutput(
        constants_name="UUID8",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR_SERIALIZED,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "uuid_value": PtSupportedTypeOutput(
        constants_name="UUID_VALUE",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR_SERIALIZED,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "websocket_url": PtSupportedTypeOutput(
        constants_name="WEBSOCKET_URL",
        elastic_mapping={"ignore_above": 8191, "type": "keyword"},
        pt_type=PtType.URL,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
}

require_unique_supported_type_field_names(
    tuple(_PT_SUPPORTED_TYPE_OUTPUTS),
    registry_name="_PT_SUPPORTED_TYPE_OUTPUTS",
)


@dataclass(frozen=True, kw_only=True, slots=True)
class PtSupportedTypeCase:
    """SupportedTypeCase plus pydantic_to schema/converter expectations."""

    constants_name: str
    elastic_mapping: Mapping[str, Any]
    field_name: str
    pt_type: PtType
    pyarrow_type: str
    python_type: TypeForm[object]
    typescript_type: str


def _build_pt_supported_type_cases() -> tuple[PtSupportedTypeCase, ...]:
    """Join cases registry rows with pydantic_to expected outputs."""
    missing_field_names = tuple(
        sorted(
            set(_PT_SUPPORTED_TYPE_OUTPUTS)
            - {case.field_name for case in SUPPORTED_TYPE_CASES}
        )
    )
    if missing_field_names:
        raise ValueError(
            "pydantic_to type outputs include field_names missing from "
            f"SUPPORTED_TYPE_CASES: {missing_field_names!r}"
        )

    built_cases: list[PtSupportedTypeCase] = []
    for case in SUPPORTED_TYPE_CASES:
        output_maybe = _PT_SUPPORTED_TYPE_OUTPUTS.get(case.field_name)
        if output_maybe is None:
            raise ValueError(
                "SUPPORTED_TYPE_CASES entry has no pydantic_to output: "
                f"field_name={case.field_name!r}"
            )

        built_cases.append(
            PtSupportedTypeCase(
                constants_name=output_maybe.constants_name,
                elastic_mapping=output_maybe.elastic_mapping,
                field_name=case.field_name,
                pt_type=output_maybe.pt_type,
                pyarrow_type=output_maybe.pyarrow_type,
                python_type=(
                    case.python_type
                    if output_maybe.python_type_override is None
                    else output_maybe.python_type_override
                ),
                typescript_type=output_maybe.typescript_type,
            )
        )

    built = tuple(built_cases)
    require_unique_supported_type_field_names(
        tuple(case.field_name for case in built),
        registry_name="PT_SUPPORTED_TYPE_CASES",
    )
    return built


PT_SUPPORTED_TYPE_CASES: Final[tuple[PtSupportedTypeCase, ...]] = (
    _build_pt_supported_type_cases()
)


class PtSupportedTypesModel(SupportedTypesModel):
    """SupportedTypesModel with elastic-safe Annotated dict for schema conversion tests."""

    # Inherit SupportedTypesModel.model_config (incl. complex arbitrary-types gate on pydantic <2.9).

    dict_value: _PT_DICT_VALUE  # type: ignore[valid-type]  # runtime-constructed Annotated type alias
    mapping_value: _PT_MAPPING_VALUE  # type: ignore[valid-type]  # runtime-constructed Annotated type alias
    mutable_mapping: _PT_MUTABLE_MAPPING  # type: ignore[valid-type]  # runtime-constructed Annotated type alias
    nested_dict_list: _PT_NESTED_DICT_LIST  # type: ignore[valid-type]  # runtime-constructed Annotated type alias
    ordered_dict: _PT_ORDERED_DICT  # type: ignore[valid-type]  # runtime-constructed Annotated type alias
    type_alias_mapping: Annotated[SupportedScoreMap, PtElasticFlattenedDictField]


PtSupportedTypesModelArbitrary = SupportedTypesModelArbitrary


def pt_supported_types_model_for_case(case: SupportedTypeCase) -> type[BaseModel]:
    """Return the PtSupportedTypes* model that owns case.field_name."""
    if case.requires_arbitrary:
        return PtSupportedTypesModelArbitrary
    return PtSupportedTypesModel


_PT_SUPPORTED_DATACLASS_TYPE_OUTPUTS: Final[Mapping[str, PtSupportedTypeOutput]] = {
    "any_value": PtSupportedTypeOutput(
        constants_name="ANY_VALUE",
        elastic_mapping=_OBJECT_DISABLED,
        pt_type=PtType.ANY,
        pyarrow_type="pa.null()",
        typescript_type="unknown",
    ),
    "bool_value": PtSupportedTypeOutput(
        constants_name="BOOL_VALUE",
        elastic_mapping={"type": "boolean"},
        pt_type=PtType.BOOL,
        pyarrow_type="pa.bool_()",
        typescript_type="boolean",
    ),
    "bytes_value": PtSupportedTypeOutput(
        constants_name="BYTES_VALUE",
        elastic_mapping={"ignore_above": 8191, "type": "keyword"},
        pt_type=PtType.BYTES,
        pyarrow_type="pa.binary()",
        typescript_type="string",
    ),
    "complex_value": PtSupportedTypeOutput(
        constants_name="COMPLEX_VALUE",
        elastic_mapping={"type": "keyword"},
        pt_type=PtType.COMPLEX,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "date_value": PtSupportedTypeOutput(
        constants_name="DATE_VALUE",
        elastic_mapping={"type": "date"},
        pt_type=PtType.DATE,
        pyarrow_type="pa.date32()",
        typescript_type="string",
    ),
    "datetime_value": PtSupportedTypeOutput(
        constants_name="DATETIME_VALUE",
        elastic_mapping={"type": "date"},
        pt_type=PtType.DATETIME,
        pyarrow_type="pa.timestamp('us')",
        typescript_type="string",
    ),
    "decimal_value": PtSupportedTypeOutput(
        constants_name="DECIMAL_VALUE",
        elastic_mapping={"type": "keyword"},
        pt_type=PtType.DECIMAL,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "dict_value": PtSupportedTypeOutput(
        constants_name="DICT_VALUE",
        elastic_mapping={"type": "flattened"},
        pt_type=PtType.DICT,
        pyarrow_type="pa.map_(pa.string(), cast('Any', pa.field('value', pa.int64(), nullable=False)))",
        typescript_type="Record<string, number>",
        python_type_override=_PT_DICT_VALUE,
    ),
    "enum_value": PtSupportedTypeOutput(
        constants_name="ENUM_VALUE",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.ENUM,
        pyarrow_type="pa.string()",
        typescript_type="'active' | 'closed'",
    ),
    "float_value": PtSupportedTypeOutput(
        constants_name="FLOAT_VALUE",
        elastic_mapping={"type": "double"},
        pt_type=PtType.FLOAT,
        pyarrow_type="pa.float64()",
        typescript_type="number",
    ),
    "frozenset_value": PtSupportedTypeOutput(
        constants_name="FROZENSET_VALUE",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.SET,
        pyarrow_type="pa.list_(pa.field('item', pa.string(), nullable=False))",
        typescript_type="string[]",
    ),
    "int_enum": PtSupportedTypeOutput(
        constants_name="INT_ENUM",
        elastic_mapping={"type": "long"},
        pt_type=PtType.ENUM,
        pyarrow_type="pa.int64()",
        typescript_type="1 | 2",
    ),
    "int_value": PtSupportedTypeOutput(
        constants_name="INT_VALUE",
        elastic_mapping={"type": "long"},
        pt_type=PtType.INT,
        pyarrow_type="pa.int64()",
        typescript_type="number",
    ),
    "list_value": PtSupportedTypeOutput(
        constants_name="LIST_VALUE",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.LIST,
        pyarrow_type="pa.list_(pa.field('item', pa.string(), nullable=False))",
        typescript_type="string[]",
    ),
    "literal_value": PtSupportedTypeOutput(
        constants_name="LITERAL_VALUE",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.LITERAL,
        pyarrow_type="pa.string()",
        typescript_type="'active' | 'closed'",
    ),
    "nested_dataclass": PtSupportedTypeOutput(
        constants_name="NESTED_DATACLASS",
        elastic_mapping={"type": "object", "properties": {}},
        pt_type=PtType.DATACLASS,
        pyarrow_type="pa.struct(list(SUPPORTED_STD_DATACLASS_PYARROW_SCHEMAS))",
        typescript_type="SupportedStdDataclass",
    ),
    "nested_model": PtSupportedTypeOutput(
        constants_name="NESTED_MODEL",
        elastic_mapping={"type": "object", "properties": {}},
        pt_type=PtType.PYDANTIC_MODEL,
        pyarrow_type="pa.struct(list(SUPPORTED_NESTED_MODEL_PYARROW_SCHEMAS))",
        typescript_type="SupportedNestedModel",
    ),
    "nested_pydantic_dataclass": PtSupportedTypeOutput(
        constants_name="NESTED_PYDANTIC_DATACLASS",
        elastic_mapping={"type": "object", "properties": {}},
        pt_type=PtType.DATACLASS,
        pyarrow_type="pa.struct(list(SUPPORTED_PYDANTIC_DATACLASS_PYARROW_SCHEMAS))",
        typescript_type="SupportedPydanticDataclass",
    ),
    "optional_int": PtSupportedTypeOutput(
        constants_name="OPTIONAL_INT",
        elastic_mapping={"type": "long"},
        pt_type=PtType.INT,
        pyarrow_type="pa.int64()",
        typescript_type="number",
    ),
    "path_value": PtSupportedTypeOutput(
        constants_name="PATH_VALUE",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "set_value": PtSupportedTypeOutput(
        constants_name="SET_VALUE",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.SET,
        pyarrow_type="pa.list_(pa.field('item', pa.string(), nullable=False))",
        typescript_type="string[]",
    ),
    "str_enum": PtSupportedTypeOutput(
        constants_name="STR_ENUM",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.ENUM,
        pyarrow_type="pa.string()",
        typescript_type="'active' | 'closed'",
    ),
    "str_value": PtSupportedTypeOutput(
        constants_name="STR_VALUE",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "union_any": PtSupportedTypeOutput(
        constants_name="UNION_ANY",
        elastic_mapping=_OBJECT_DISABLED,
        pt_type=PtType.ANY,
        pyarrow_type="pa.dense_union([pa.field('member_0', pa.null()), pa.field('member_1', pa.int64())])",
        typescript_type="unknown",
    ),
    "union_bool_int": PtSupportedTypeOutput(
        constants_name="UNION_BOOL_INT",
        elastic_mapping={"type": "long"},
        pt_type=PtType.INT,
        pyarrow_type="pa.dense_union([pa.field('member_0', pa.bool_()), pa.field('member_1', pa.int64())])",
        typescript_type="number",
    ),
    "union_date_datetime": PtSupportedTypeOutput(
        constants_name="UNION_DATE_DATETIME",
        elastic_mapping={"type": "date"},
        pt_type=PtType.DATETIME,
        pyarrow_type="pa.dense_union([pa.field('member_0', pa.date32()), pa.field('member_1', pa.timestamp('us'))])",
        typescript_type="string",
    ),
    "union_enum_int": PtSupportedTypeOutput(
        constants_name="UNION_ENUM_INT",
        elastic_mapping={"type": "long"},
        pt_type=PtType.INT,
        pyarrow_type="pa.int64()",
        typescript_type="number",
    ),
    "union_float_int": PtSupportedTypeOutput(
        constants_name="UNION_FLOAT_INT",
        elastic_mapping={"type": "double"},
        pt_type=PtType.FLOAT,
        pyarrow_type="pa.dense_union([pa.field('member_0', pa.float64()), pa.field('member_1', pa.int64())])",
        typescript_type="number",
    ),
    "union_list": PtSupportedTypeOutput(
        constants_name="UNION_LIST",
        elastic_mapping=_OBJECT_DISABLED,
        pt_type=PtType.CUSTOM_OBJECT,
        pyarrow_type="pa.dense_union([pa.field('member_0', pa.list_(pa.field('item', pa.int64(), nullable=False))), pa.field('member_1', pa.list_(pa.field('item', pa.string(), nullable=False)))])",
        typescript_type="unknown",
    ),
    "union_literal_int": PtSupportedTypeOutput(
        constants_name="UNION_LITERAL_INT",
        elastic_mapping={"type": "long"},
        pt_type=PtType.INT,
        pyarrow_type="pa.int64()",
        typescript_type="number",
    ),
    "union_models": PtSupportedTypeOutput(
        constants_name="UNION_MODELS",
        elastic_mapping={"type": "object", "properties": {}},
        pt_type=PtType.CUSTOM_OBJECT,
        pyarrow_type="pa.dense_union([pa.field('member_0', pa.struct(list(SUPPORTED_NESTED_MODEL_PYARROW_SCHEMAS))), pa.field('member_1', pa.struct(list(SUPPORTED_STD_DATACLASS_PYARROW_SCHEMAS)))])",
        typescript_type="SupportedNestedModel | SupportedStdDataclass",
    ),
    "union_optional": PtSupportedTypeOutput(
        constants_name="UNION_OPTIONAL",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR,
        pyarrow_type="pa.dense_union([pa.field('member_0', pa.int64()), pa.field('member_1', pa.string())])",
        typescript_type="string",
    ),
    "union_secret": PtSupportedTypeOutput(
        constants_name="UNION_SECRET",
        elastic_mapping={"doc_values": False, "index": False, "type": "keyword"},
        pt_type=PtType.STR_SECRET,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
    "union_wrapped": PtSupportedTypeOutput(
        constants_name="UNION_WRAPPED",
        elastic_mapping={"type": "double"},
        pt_type=PtType.FLOAT,
        pyarrow_type="pa.dense_union([pa.field('member_0', pa.int64()), pa.field('member_1', pa.float64())])",
        typescript_type="number",
    ),
    "uuid_value": PtSupportedTypeOutput(
        constants_name="UUID_VALUE",
        elastic_mapping=_TEXT_WITH_KEYWORD,
        pt_type=PtType.STR_SERIALIZED,
        pyarrow_type="pa.string()",
        typescript_type="string",
    ),
}

require_unique_supported_type_field_names(
    tuple(_PT_SUPPORTED_DATACLASS_TYPE_OUTPUTS),
    registry_name="_PT_SUPPORTED_DATACLASS_TYPE_OUTPUTS",
)


def _build_pt_supported_dataclass_type_cases() -> tuple[PtSupportedTypeCase, ...]:
    """Join dataclass registry rows with pydantic_to expected outputs."""
    missing_field_names = tuple(
        sorted(
            set(_PT_SUPPORTED_DATACLASS_TYPE_OUTPUTS)
            - {case.field_name for case in SUPPORTED_DATACLASS_TYPE_CASES}
        )
    )
    if missing_field_names:
        raise ValueError(
            "pydantic_to dataclass type outputs include field_names missing from "
            f"SUPPORTED_DATACLASS_TYPE_CASES: {missing_field_names!r}"
        )

    built_cases: list[PtSupportedTypeCase] = []
    for case in SUPPORTED_DATACLASS_TYPE_CASES:
        output_maybe = _PT_SUPPORTED_DATACLASS_TYPE_OUTPUTS.get(case.field_name)
        if output_maybe is None:
            raise ValueError(
                "SUPPORTED_DATACLASS_TYPE_CASES entry has no pydantic_to output: "
                f"field_name={case.field_name!r}"
            )

        built_cases.append(
            PtSupportedTypeCase(
                constants_name=output_maybe.constants_name,
                elastic_mapping=output_maybe.elastic_mapping,
                field_name=case.field_name,
                pt_type=output_maybe.pt_type,
                pyarrow_type=output_maybe.pyarrow_type,
                python_type=(
                    case.python_type
                    if output_maybe.python_type_override is None
                    else output_maybe.python_type_override
                ),
                typescript_type=output_maybe.typescript_type,
            )
        )

    built = tuple(built_cases)
    require_unique_supported_type_field_names(
        tuple(case.field_name for case in built),
        registry_name="PT_SUPPORTED_DATACLASS_TYPE_CASES",
    )
    return built


PT_SUPPORTED_DATACLASS_TYPE_CASES: Final[tuple[PtSupportedTypeCase, ...]] = (
    _build_pt_supported_dataclass_type_cases()
)


@dataclass(frozen=True, kw_only=True, slots=True)
class PtSupportedTypesDataclass(SupportedTypesDataclass):
    """SupportedTypesDataclass with elastic-safe Annotated dict for schema conversion tests."""

    dict_value: _PT_DICT_VALUE  # type: ignore[valid-type]  # runtime-constructed Annotated type alias


def pt_supported_types_dataclass_for_case(
    _case: SupportedTypeCase | PtSupportedTypeCase,
) -> type[PtSupportedTypesDataclass]:
    """Return the PtSupportedTypesDataclass root used for dataclass registry cases."""
    return PtSupportedTypesDataclass


class PtSupportedTypesTypedDict(SupportedTypesTypedDict):
    """SupportedTypesTypedDict with elastic-safe Annotated dict for schema conversion tests."""

    dict_value: _PT_DICT_VALUE  # type: ignore[valid-type]  # runtime-constructed Annotated type alias overrides inherited TypedDict key


def pt_supported_types_typed_dict_for_case(
    _case: SupportedTypeCase | PtSupportedTypeCase,
) -> type[PtSupportedTypesTypedDict]:
    """Return the PtSupportedTypesTypedDict root used for TypedDict registry cases."""
    return PtSupportedTypesTypedDict
