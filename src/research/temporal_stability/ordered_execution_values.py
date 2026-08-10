"""Immutable ordered structural runtime values for A7 primitive execution."""

from __future__ import annotations

from dataclasses import dataclass

from src.research.temporal_stability.execution_values import (
    Binary64Value,
    BooleanValue,
    EnumValue,
    IntegerValue,
    JsonArrayValue,
    JsonBinary64Value,
    JsonBooleanValue,
    JsonIntegerValue,
    JsonNullValue,
    JsonObjectValue,
    JsonStringValue,
    RawBytesValue,
    Sha256HexValue,
    Utf8StringValue,
)
from src.research.temporal_stability.primitive_contract_domain import (
    ExecutionValueKind,
)


__all__ = (
    "FieldIdentity",
    "OrderedSequenceValue",
    "RowValue",
    "TableField",
    "TableSchema",
    "TableValue",
)


_KIND_TO_EXACT_CARRIER = (
    (ExecutionValueKind.BOOLEAN, BooleanValue),
    (ExecutionValueKind.INTEGER, IntegerValue),
    (ExecutionValueKind.BINARY64, Binary64Value),
    (ExecutionValueKind.UTF8_STRING, Utf8StringValue),
    (ExecutionValueKind.ENUM_VALUE, EnumValue),
    (ExecutionValueKind.RAW_BYTES, RawBytesValue),
    (ExecutionValueKind.SHA256_HEX, Sha256HexValue),
    (ExecutionValueKind.JSON_NULL, JsonNullValue),
    (ExecutionValueKind.JSON_BOOLEAN, JsonBooleanValue),
    (ExecutionValueKind.JSON_INTEGER, JsonIntegerValue),
    (ExecutionValueKind.JSON_BINARY64, JsonBinary64Value),
    (ExecutionValueKind.JSON_STRING, JsonStringValue),
    (ExecutionValueKind.JSON_ARRAY, JsonArrayValue),
    (ExecutionValueKind.JSON_OBJECT, JsonObjectValue),
)


def _require_exact_utf8_string(value: object, field_name: str) -> str:
    if type(value) is not str:
        raise TypeError(f"{field_name} must be an exact str")
    if not value:
        raise ValueError(f"{field_name} must be nonempty")
    try:
        value.encode("utf-8", errors="strict")
    except UnicodeEncodeError as error:
        raise ValueError(f"{field_name} must be valid UTF-8") from error
    return value


def _require_exact_kind(value: object, field_name: str) -> ExecutionValueKind:
    if type(value) is not ExecutionValueKind:
        raise TypeError(f"{field_name} must be an exact ExecutionValueKind")
    return value


def _require_exact_bool(value: object, field_name: str) -> bool:
    if type(value) is not bool:
        raise TypeError(f"{field_name} must be an exact bool")
    return value


def _carrier_for_kind(kind: ExecutionValueKind) -> type[object]:
    for expected_kind, carrier in _KIND_TO_EXACT_CARRIER:
        if kind is expected_kind:
            return carrier
    raise ValueError(
        f"execution kind {kind.value!r} has no scalar/JSON runtime carrier"
    )


def _validate_exact_value_kind(
    value: object,
    kind: ExecutionValueKind,
    *,
    nullable: bool,
) -> None:
    if value is None:
        if nullable:
            return
        raise ValueError("NULL_VALUE requires an explicitly nullable field")

    carrier = _carrier_for_kind(kind)
    if type(value) is not carrier:
        raise TypeError(
            f"value must be exact {carrier.__name__} for execution kind "
            f"{kind.value}"
        )


@dataclass(frozen=True)
class FieldIdentity:
    origin_alias: str
    origin_field_name: str

    def __post_init__(self) -> None:
        _require_exact_utf8_string(self.origin_alias, "origin_alias")
        _require_exact_utf8_string(
            self.origin_field_name,
            "origin_field_name",
        )


@dataclass(frozen=True)
class TableField:
    identity: FieldIdentity
    display_name: str
    value_kind: ExecutionValueKind
    nullable: bool

    def __post_init__(self) -> None:
        if type(self.identity) is not FieldIdentity:
            raise TypeError("identity must be an exact FieldIdentity")
        _require_exact_utf8_string(self.display_name, "display_name")
        _require_exact_kind(self.value_kind, "value_kind")
        _require_exact_bool(self.nullable, "nullable")
        _carrier_for_kind(self.value_kind)


@dataclass(frozen=True)
class TableSchema:
    fields: tuple[TableField, ...]

    def __post_init__(self) -> None:
        if type(self.fields) is not tuple:
            raise TypeError("fields must be an exact tuple")
        if any(type(field) is not TableField for field in self.fields):
            raise TypeError("fields must contain exact TableField values")

        identities = tuple(field.identity for field in self.fields)
        display_names = tuple(field.display_name for field in self.fields)

        if len(set(identities)) != len(identities):
            raise ValueError("field identities must be unique")
        if len(set(display_names)) != len(display_names):
            raise ValueError("field display names must be unique")


@dataclass(frozen=True)
class RowValue:
    schema: TableSchema
    values: tuple[object | None, ...]

    def __post_init__(self) -> None:
        if type(self.schema) is not TableSchema:
            raise TypeError("schema must be an exact TableSchema")
        if type(self.values) is not tuple:
            raise TypeError("values must be an exact tuple")
        if len(self.values) != len(self.schema.fields):
            raise ValueError("row width must equal schema field count")

        for field, value in zip(
            self.schema.fields,
            self.values,
            strict=True,
        ):
            _validate_exact_value_kind(
                value,
                field.value_kind,
                nullable=field.nullable,
            )


@dataclass(frozen=True)
class TableValue:
    schema: TableSchema
    rows: tuple[RowValue, ...]

    def __post_init__(self) -> None:
        if type(self.schema) is not TableSchema:
            raise TypeError("schema must be an exact TableSchema")
        if type(self.rows) is not tuple:
            raise TypeError("rows must be an exact tuple")

        for row in self.rows:
            if type(row) is not RowValue:
                raise TypeError("rows must contain exact RowValue values")
            if row.schema is not self.schema:
                raise ValueError(
                    "every row must be bound to the exact table schema object"
                )


@dataclass(frozen=True)
class OrderedSequenceValue:
    member_kind: ExecutionValueKind
    members: tuple[object, ...]

    def __post_init__(self) -> None:
        kind = _require_exact_kind(self.member_kind, "member_kind")
        if type(self.members) is not tuple:
            raise TypeError("members must be an exact tuple")

        carrier = _carrier_for_kind(kind)
        if any(type(member) is not carrier for member in self.members):
            raise TypeError(
                "ordered sequence members must have one exact execution kind"
            )
