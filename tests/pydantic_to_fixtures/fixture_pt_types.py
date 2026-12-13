"""Example models, dataclasses, enums, and TypedDicts for pydantic_to tests."""

from __future__ import annotations

import sys
from collections.abc import Mapping
from dataclasses import InitVar, dataclass
from datetime import date
from decimal import Decimal
from enum import Enum, Flag, IntEnum, IntFlag
from fractions import Fraction
from typing import Annotated, Any, ClassVar, Literal

if sys.version_info >= (3, 11):
    from enum import StrEnum
else:

    class StrEnum(str, Enum):
        """Minimal StrEnum stand-in for Python < 3.11."""


from pydantic import BaseModel, ConfigDict, Field
from typing_extensions import NotRequired, Required, TypeAliasType, TypedDict

if sys.version_info >= (3, 15):
    from typing import TypeForm
else:
    from typing_extensions import TypeForm

from pydantic_to.pt_custom_annotations import (
    PtCustomElasticAnnotation,
    PtCustomPyArrowAnnotation,
    PtCustomTypeScriptAnnotation,
    PtElasticFlattenedDictField,
    PtElasticTextField,
    PtTypescriptDateField,
    PtTypescriptNumberField,
    PtTypescriptReadonlyField,
)


class PtCustomElasticMapAnnotation(PtCustomElasticAnnotation):
    """Custom consumer-defined Elastic annotation used by extension tests."""

    python_type = Mapping

    @classmethod
    def get_dynamic_templates(
        cls, field_name: str, field_path: str
    ) -> tuple[dict[str, Any], ...]:
        """Return a keyword dynamic template for values below the field."""
        return (
            {
                f"{field_name}_keyword": {
                    "mapping": {"type": "keyword"},
                    "path_match": f"{field_path}.*",
                }
            },
        )

    @classmethod
    def get_new_default_mapping(cls, type_hint: TypeForm[object]) -> dict[str, Any]:
        """Return the custom field mapping."""
        return {"dynamic": "strict", "type": "object"}


class PtCustomElasticMapExampleModel(BaseModel):
    """Model carrying a consumer-defined Elastic annotation."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    custom_values: Annotated[Mapping[str, str], PtCustomElasticMapAnnotation]


class PtCustomElasticMapListExampleModel(BaseModel):
    """Nested arrays carrying custom annotation templates at their field path."""

    custom_values: Annotated[
        list[list[Annotated[Mapping[str, str], PtCustomElasticMapAnnotation]]],
        "collection-metadata",
    ]


class PtCustomFraction(Fraction):
    """Fraction subclass used to verify independent numeric type dispatch."""


class PtCustomOpaqueType:
    """Opaque custom class without a supported schema representation."""


class PtCustomTypescriptArrayAnnotation(PtCustomTypeScriptAnnotation):
    """Custom modifier that makes annotation ordering observable."""

    python_type = None

    @classmethod
    def modify_type(cls, type_hint: TypeForm[object], typescript_type: str) -> str:
        """Wrap the existing type in a mutable Array container."""
        return f"Array<{typescript_type}>"


class PtCustomTypescriptReplacementAnnotation(PtCustomTypeScriptAnnotation):
    """Custom replacement accepting every Python field type."""

    python_type = None

    @classmethod
    def get_new_default_type(cls, type_hint: TypeForm[object]) -> str:
        """Return the custom replacement type."""
        return "CustomValue"


class PtCustomTypescriptTypedDict(TypedDict):
    """TypedDict combining configured defaults with TypeScript annotation overrides."""

    date_value: Annotated[date, PtTypescriptDateField]
    numeric_value: Annotated[Decimal, PtTypescriptNumberField]
    readonly_values: Annotated[list[int], PtTypescriptReadonlyField]
    string_value: str


class PtCustomTypedDict(TypedDict, total=False):
    """Opaque custom fields preserve explicit TypedDict requiredness."""

    optional: Annotated[NotRequired[PtCustomOpaqueType], "metadata"]
    required: Required[PtCustomOpaqueType]


class PtExampleBoolEnum(Enum):
    """Boolean Enum for TypeScript constants literal tests."""

    DISABLED = False
    ENABLED = True


@dataclass(frozen=True, kw_only=True, slots=True)
class PtExampleDataclass:
    """Minimal stdlib dataclass for pydantic_to root/nested fixture factories."""

    value: str


class PtExampleFlag(Flag):
    """Flag Enum for TypeScript constants literal tests."""

    READ = 1
    WRITE = 2


class PtExampleFloatEnum(Enum):
    """Float Enum for TypeScript constants literal tests."""

    HALF = 0.5
    WHOLE = 1.0


class PtExampleIntEnum(IntEnum):
    """IntEnum for TypeScript constants literal tests."""

    HIGH = 2
    LOW = 1


@dataclass(frozen=True, kw_only=True, slots=True)
class PtExampleDisplayNameValue:
    """Value object exposing a display_name string for Enum constant tests."""

    display_name: str


class PtExampleDisplayNameEnum(Enum):
    """Enum whose member values expose display_name strings."""

    ADMIN = PtExampleDisplayNameValue(display_name="Administrator")
    VIEWER = PtExampleDisplayNameValue(display_name="Viewer")


class PtExampleIntFlag(IntFlag):
    """IntFlag for TypeScript constants literal tests."""

    READ = 1
    WRITE = 2


class PtExampleModel(BaseModel):
    """Minimal Pydantic model for pydantic_to fixture factories."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    value: str


class PtExampleStatusEnum(StrEnum):
    """String Enum with a protected member for constants skip tests."""

    ACTIVE = "active"
    CLOSED = "closed"
    _INTERNAL = "internal"


class PtExampleStringSubclass(str):
    """String subclass for enum constant annotation tests."""

    __slots__ = ()


class PtExampleUnicodeEnum(Enum):
    """Enum with string values that must survive generated Python source unchanged."""

    ASTRAL = "😀"
    CONTROL = "\x00"
    LONE_SURROGATE = "\ud800"
    SUBCLASS = PtExampleStringSubclass("subclass")


class PtExampleUnsupportedEnum(Enum):
    """Enum with a non-literal tuple value for error handling tests."""

    PAIR = (1, 2)


class PtInvalidNestedAnnotationTypedDict(TypedDict):
    """An invalid marker inside nested arrays must fail schema generation."""

    values: list[list[Annotated[int, PtElasticTextField]]]


class PtInvalidOverriddenAnnotationTypedDict(TypedDict):
    """A mapping replacement must still validate markers on its child values."""

    values: Annotated[
        dict[str, Annotated[int, PtElasticTextField]],
        PtElasticFlattenedDictField,
        PtCustomTypeScriptAnnotation,
        PtTypescriptDateField,
        PtTypescriptNumberField,
        PtTypescriptReadonlyField,
    ]


@dataclass(frozen=True, kw_only=True, slots=True)
class PtNestedExampleDataclass:
    """Nested dataclass used by dataclass traversal fixtures."""

    flag: bool


class PtNestedExampleModel(BaseModel):
    """Nested model used by richer pydantic_to traversal fixtures."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    flag: bool


class PtNestedUnionFirst(BaseModel):
    """First nested shared object branch."""

    first: int


class PtNestedUnionSecond(BaseModel):
    """Second nested shared object branch."""

    second: bool


class PtNullableAnnotationTypedDict(TypedDict):
    """Nullable fields retain their mapping markers and nested model fields."""

    mapping: Annotated[dict[str, int] | None, PtElasticFlattenedDictField]
    model: PtNestedExampleModel | None
    text: Annotated[str | None, PtElasticTextField]


class PtOptionalTypedDict(TypedDict, total=False):
    """TypedDict with optional defaults and an explicitly required nullable key."""

    nullable: Required[int | None]
    optional: int


class PtRecursiveTypedDict(PtOptionalTypedDict):
    """Inherited TypedDict with required, optional, and recursive fields."""

    children: NotRequired[list[list[PtRecursiveTypedDict]]]
    name: str
    note: NotRequired[str]


@dataclass(frozen=True, kw_only=True, slots=True)
class PtSelfReferencingExampleDataclass:
    """Dataclass that nests itself for cycle-guard traversal tests."""

    value: str
    nested: PtSelfReferencingExampleDataclass | None = None


class PtSelfReferencingExampleModel(BaseModel):
    """Model that nests itself for cycle-guard traversal tests."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    nested: PtSelfReferencingExampleModel | None = None
    value: str


@dataclass(frozen=True, kw_only=True, slots=True)
class PtSkipFieldsExampleDataclass:
    """Dataclass with public, protected, ClassVar, and InitVar names for skip tests."""

    public_value: str
    class_var_value: ClassVar[str] = "class"
    init_var_value: InitVar[str] = "init"
    _protected_value: str = "protected"


class PtSkipFieldsExampleModel(BaseModel):
    """Model with public and protected names for should_skip_field tests."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    public_value: str
    _protected_value: str = "protected"


class PtStyleOrderExampleEnum(Enum):
    """Enum with unsorted members and a protected member for output option tests."""

    ZEBRA = "zebra"
    ALPHA = "alpha"
    _INTERNAL = "internal"


class PtStyleOrderExampleModel(BaseModel):
    """Keep deliberately unsorted fields to verify opt-in output sorting."""

    zebra: bool
    alpha: str


class PtStructuredUnionConflict(BaseModel):
    """Union variant with a conflicting nested property type."""

    shared: int


class PtStructuredUnionConflictOwner(BaseModel):
    """Model using a union whose variants have a conflicting nested property type."""

    choice: PtStructuredUnionFirst | PtStructuredUnionConflict


class PtStructuredUnionFirst(BaseModel):
    """First discriminated union variant with nested properties."""

    kind: Literal["first"]
    shared: PtNestedUnionFirst


class PtStructuredUnionOwner(BaseModel):
    """Model using discriminated unions directly and in nested collections."""

    choice: Annotated[
        PtStructuredUnionFirst | PtStructuredUnionSecond, Field(discriminator="kind")
    ]
    choices: list[list[PtStructuredUnionFirst | PtStructuredUnionSecond]]
    typed: PtRecursiveTypedDict


class PtStructuredUnionSecond(BaseModel):
    """Second discriminated union variant with nested properties."""

    kind: Literal["second"]
    shared: PtNestedUnionSecond


class PtTerminalMappingOwner(TypedDict):
    """Structured field containing child dynamic templates for terminal mapping tests."""

    nested: PtCustomElasticMapExampleModel


class PtTraversalDataclassOwnerExampleModel(BaseModel):
    """Model owning nested/list dataclass fields for traversal tests."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    nested: PtNestedExampleDataclass
    nested_list: list[PtNestedExampleDataclass]
    value: str


class PtTraversalExampleModel(BaseModel):
    """Model with nested/optional/list fields for traversal tests."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    count: int | None = None
    nested: PtNestedExampleModel
    tags: list[str]
    value: str


class PtUnmarkedDictExampleModel(BaseModel):
    """Model with an unmarked dict field for Elastic converter error tests."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    scores: dict[str, float]


class PtPyArrowOtherStringField(PtCustomPyArrowAnnotation):
    """A distinct replacement marker used to test conflicts."""

    python_type = str

    @classmethod
    def get_new_default_type(cls, type_hint: Any) -> str:
        """Supply a replacement Arrow string type."""
        return "pa.string()"


class PtPyArrowSizedBinaryField(PtCustomPyArrowAnnotation):
    """Supply distinct fixed-size types for dense-union boundary coverage."""

    python_type = bytes
    binary_size = 0

    @classmethod
    def get_new_default_type(cls, type_hint: Any) -> str:
        """Return a fixed-size binary expression configured on the marker subclass."""
        return f"pa.binary({cls.binary_size})"


class PyArrowNullableEnum(Enum):
    """Enum mixing a normal value and a permitted null value."""

    VALUE = "a"
    MISSING = None


PyArrowNullableAlias = TypeAliasType("PyArrowNullableAlias", int | None)


PyArrowInvalidStringAlias = TypeAliasType(
    "PyArrowInvalidStringAlias", Annotated[int, PtPyArrowOtherStringField]
)
