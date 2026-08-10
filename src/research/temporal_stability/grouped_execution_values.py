"""Immutable grouped-table runtime values for A7 primitive execution."""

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
from src.research.temporal_stability.ordered_execution_values import (
    RowValue,
    TableField,
    TableSchema,
)
from src.research.temporal_stability.primitive_contract_domain import (
    ExecutionValueKind,
)


__all__ = (
    "GroupedTableGroup",
    "GroupedTableValue",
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


def _carrier_for_kind(kind: ExecutionValueKind) -> type[object]:
    for expected_kind, carrier in _KIND_TO_EXACT_CARRIER:
        if kind is expected_kind:
            return carrier
    raise ValueError(
        f"execution kind {kind.value!r} has no scalar/JSON runtime carrier"
    )


def _validate_key_value(
    value: object | None,
    field: TableField,
) -> None:
    if value is None:
        if field.nullable:
            return
        raise ValueError(
            "NULL_VALUE requires an explicitly nullable key field"
        )

    carrier = _carrier_for_kind(field.value_kind)
    if type(value) is not carrier:
        raise TypeError(
            f"group key value must be exact {carrier.__name__} for "
            f"execution kind {field.value_kind.value}"
        )


@dataclass(frozen=True)
class GroupedTableGroup:
    exact_typed_key_tuple: tuple[object | None, ...]
    ordered_source_members: tuple[RowValue, ...]

    def __post_init__(self) -> None:
        if type(self.exact_typed_key_tuple) is not tuple:
            raise TypeError(
                "exact_typed_key_tuple must be an exact tuple"
            )
        if type(self.ordered_source_members) is not tuple:
            raise TypeError(
                "ordered_source_members must be an exact tuple"
            )
        if any(
            type(member) is not RowValue
            for member in self.ordered_source_members
        ):
            raise TypeError(
                "ordered_source_members must contain exact RowValue values"
            )


@dataclass(frozen=True)
class GroupedTableValue:
    source_schema: TableSchema
    ordered_key_fields: tuple[TableField, ...]
    ordered_groups: tuple[GroupedTableGroup, ...]

    def __post_init__(self) -> None:
        if type(self.source_schema) is not TableSchema:
            raise TypeError(
                "source_schema must be an exact TableSchema"
            )
        if type(self.ordered_key_fields) is not tuple:
            raise TypeError(
                "ordered_key_fields must be an exact tuple"
            )
        if type(self.ordered_groups) is not tuple:
            raise TypeError(
                "ordered_groups must be an exact tuple"
            )

        if any(
            type(field) is not TableField
            for field in self.ordered_key_fields
        ):
            raise TypeError(
                "ordered_key_fields must contain exact TableField values"
            )

        if any(
            type(group) is not GroupedTableGroup
            for group in self.ordered_groups
        ):
            raise TypeError(
                "ordered_groups must contain exact GroupedTableGroup values"
            )

        if not self.ordered_key_fields:
            raise ValueError(
                "ordered_key_fields must be nonempty"
            )

        seen_field_ids: set[int] = set()

        for key_field in self.ordered_key_fields:
            matching_count = sum(
                source_field is key_field
                for source_field in self.source_schema.fields
            )

            if matching_count != 1:
                raise ValueError(
                    "every key field must be the exact source schema "
                    "field object"
                )

            field_object_id = id(key_field)
            if field_object_id in seen_field_ids:
                raise ValueError(
                    "ordered_key_fields must be unique"
                )

            seen_field_ids.add(field_object_id)

        for group in self.ordered_groups:
            if len(group.exact_typed_key_tuple) != len(
                self.ordered_key_fields
            ):
                raise ValueError(
                    "group key width must equal ordered key field count"
                )

            for key_value, key_field in zip(
                group.exact_typed_key_tuple,
                self.ordered_key_fields,
                strict=True,
            ):
                _validate_key_value(
                    key_value,
                    key_field,
                )

            for member in group.ordered_source_members:
                if member.schema is not self.source_schema:
                    raise ValueError(
                        "every group member must bind to the exact "
                        "source schema object"
                    )
