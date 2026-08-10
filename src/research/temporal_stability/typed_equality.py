"""Exact typed equality core for closed A7 execution values."""

from __future__ import annotations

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
    OrderedSequenceValue,
    RowValue,
    TableSchema,
    TableValue,
)


__all__ = ("exact_typed_equal",)


_DIRECT_VALUE_TYPES = (
    BooleanValue,
    IntegerValue,
    Utf8StringValue,
    EnumValue,
    RawBytesValue,
    Sha256HexValue,
    JsonBooleanValue,
    JsonIntegerValue,
    JsonStringValue,
)


def _fail_unsupported(value: object) -> None:
    raise TypeError(
        f"unsupported exact typed equality value: {type(value).__name__}"
    )


def _schemas_equal(left: TableSchema, right: TableSchema) -> bool:
    if type(left) is not TableSchema or type(right) is not TableSchema:
        raise TypeError("schema equality requires exact TableSchema values")

    if len(left.fields) != len(right.fields):
        return False

    return all(
        left_field == right_field
        for left_field, right_field in zip(
            left.fields,
            right.fields,
            strict=True,
        )
    )


def _json_array_equal(
    left: JsonArrayValue,
    right: JsonArrayValue,
) -> bool:
    if len(left.items) != len(right.items):
        return False

    return all(
        exact_typed_equal(left_item, right_item)
        for left_item, right_item in zip(
            left.items,
            right.items,
            strict=True,
        )
    )


def _json_object_equal(
    left: JsonObjectValue,
    right: JsonObjectValue,
) -> bool:
    if len(left.items) != len(right.items):
        return False

    for left_entry, right_entry in zip(
        left.items,
        right.items,
        strict=True,
    ):
        left_key, left_value = left_entry
        right_key, right_value = right_entry

        if left_key != right_key:
            return False
        if not exact_typed_equal(left_value, right_value):
            return False

    return True


def _ordered_sequence_equal(
    left: OrderedSequenceValue,
    right: OrderedSequenceValue,
) -> bool:
    if left.member_kind is not right.member_kind:
        raise TypeError(
            "ordered sequences must have the same exact member kind"
        )

    if len(left.members) != len(right.members):
        return False

    return all(
        exact_typed_equal(left_member, right_member)
        for left_member, right_member in zip(
            left.members,
            right.members,
            strict=True,
        )
    )


def _row_equal(left: RowValue, right: RowValue) -> bool:
    if not _schemas_equal(left.schema, right.schema):
        return False

    if len(left.values) != len(right.values):
        return False

    for field, left_value, right_value in zip(
        left.schema.fields,
        left.values,
        right.values,
        strict=True,
    ):
        if left_value is None or right_value is None:
            if not field.nullable:
                raise ValueError(
                    "NULL_VALUE encountered in a non-nullable field"
                )
            if left_value is None and right_value is None:
                continue
            return False

        if not exact_typed_equal(left_value, right_value):
            return False

    return True


def _table_equal(left: TableValue, right: TableValue) -> bool:
    if not _schemas_equal(left.schema, right.schema):
        return False

    if len(left.rows) != len(right.rows):
        return False

    return all(
        _row_equal(left_row, right_row)
        for left_row, right_row in zip(
            left.rows,
            right.rows,
            strict=True,
        )
    )


def exact_typed_equal(left: object, right: object) -> bool:
    """Compare closed A7 values without inventing owner-specific float policy."""

    if type(left) is not type(right):
        raise TypeError(
            "exact typed equality requires the same exact execution value kind"
        )

    if type(left) in (Binary64Value, JsonBinary64Value):
        raise ValueError(
            "binary64 equality requires an explicit owner-specific policy"
        )

    if type(left) in _DIRECT_VALUE_TYPES:
        return left.value == right.value

    if type(left) is JsonNullValue:
        return True

    if type(left) is JsonArrayValue:
        return _json_array_equal(left, right)

    if type(left) is JsonObjectValue:
        return _json_object_equal(left, right)

    if type(left) is OrderedSequenceValue:
        return _ordered_sequence_equal(left, right)

    if type(left) is RowValue:
        return _row_equal(left, right)

    if type(left) is TableValue:
        return _table_equal(left, right)

    _fail_unsupported(left)
