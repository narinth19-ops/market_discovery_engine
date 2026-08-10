from __future__ import annotations

import importlib

import pytest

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
    FieldIdentity,
    OrderedSequenceValue,
    RowValue,
    TableField,
    TableSchema,
    TableValue,
)
from src.research.temporal_stability.primitive_contract_domain import (
    ExecutionValueKind,
)


MODULE = "src.research.temporal_stability.typed_equality"
PUBLIC_API = ("exact_typed_equal",)


def _module():
    return importlib.import_module(MODULE)


def _schema() -> TableSchema:
    return TableSchema(
        (
            TableField(
                FieldIdentity("source", "candidate"),
                "candidate",
                ExecutionValueKind.UTF8_STRING,
                False,
            ),
            TableField(
                FieldIdentity("source", "count"),
                "count",
                ExecutionValueKind.INTEGER,
                False,
            ),
            TableField(
                FieldIdentity("source", "note"),
                "note",
                ExecutionValueKind.UTF8_STRING,
                True,
            ),
        )
    )


def test_public_api_is_exact() -> None:
    module = _module()
    assert module.__all__ == PUBLIC_API
    assert callable(module.exact_typed_equal)


@pytest.mark.parametrize(
    "left,right,expected",
    (
        (BooleanValue(True), BooleanValue(True), True),
        (BooleanValue(True), BooleanValue(False), False),
        (IntegerValue(7), IntegerValue(7), True),
        (IntegerValue(7), IntegerValue(8), False),
        (Utf8StringValue("é"), Utf8StringValue("é"), True),
        (Utf8StringValue("é"), Utf8StringValue("e\u0301"), False),
        (EnumValue("EQ"), EnumValue("EQ"), True),
        (EnumValue("EQ"), EnumValue("eq"), False),
        (RawBytesValue(b"a"), RawBytesValue(b"a"), True),
        (RawBytesValue(b"a"), RawBytesValue(b"b"), False),
        (
            Sha256HexValue("a" * 64),
            Sha256HexValue("a" * 64),
            True,
        ),
        (
            Sha256HexValue("a" * 64),
            Sha256HexValue("b" * 64),
            False,
        ),
    ),
)
def test_exact_non_binary_scalar_equality(
    left: object,
    right: object,
    expected: bool,
) -> None:
    module = _module()
    assert module.exact_typed_equal(left, right) is expected


@pytest.mark.parametrize(
    "left,right",
    (
        (BooleanValue(True), IntegerValue(1)),
        (Utf8StringValue("EQ"), EnumValue("EQ")),
        (Utf8StringValue("a"), RawBytesValue(b"a")),
        (IntegerValue(1), JsonIntegerValue(1)),
        (True, BooleanValue(True)),
        (1, IntegerValue(1)),
        ("x", Utf8StringValue("x")),
        (None, None),
    ),
)
def test_cross_kind_and_native_values_fail_closed(
    left: object,
    right: object,
) -> None:
    module = _module()

    with pytest.raises((TypeError, ValueError)):
        module.exact_typed_equal(left, right)


def test_binary64_requires_owner_specific_policy() -> None:
    module = _module()

    values = (
        (
            Binary64Value(0x3FF0000000000000),
            Binary64Value(0x3FF0000000000000),
        ),
        (
            Binary64Value(0x0000000000000000),
            Binary64Value(0x8000000000000000),
        ),
        (
            Binary64Value(0x7FF8000000000001),
            Binary64Value(0x7FF8000000000001),
        ),
        (
            JsonBinary64Value(0x3FF0000000000000),
            JsonBinary64Value(0x3FF0000000000000),
        ),
    )

    for left, right in values:
        with pytest.raises((TypeError, ValueError)):
            module.exact_typed_equal(left, right)


def test_json_exact_tags_and_recursive_values_are_compared() -> None:
    module = _module()

    first = JsonObjectValue(
        (
            ("flag", JsonBooleanValue(True)),
            (
                "values",
                JsonArrayValue(
                    (
                        JsonNullValue(),
                        JsonIntegerValue(7),
                        JsonStringValue("x"),
                    )
                ),
            ),
        )
    )
    same = JsonObjectValue(
        (
            ("flag", JsonBooleanValue(True)),
            (
                "values",
                JsonArrayValue(
                    (
                        JsonNullValue(),
                        JsonIntegerValue(7),
                        JsonStringValue("x"),
                    )
                ),
            ),
        )
    )
    changed = JsonObjectValue(
        (
            ("flag", JsonBooleanValue(True)),
            (
                "values",
                JsonArrayValue(
                    (
                        JsonNullValue(),
                        JsonIntegerValue(8),
                        JsonStringValue("x"),
                    )
                ),
            ),
        )
    )

    assert module.exact_typed_equal(first, same) is True
    assert module.exact_typed_equal(first, changed) is False


def test_json_object_order_is_semantically_observable() -> None:
    module = _module()

    first = JsonObjectValue(
        (
            ("a", JsonIntegerValue(1)),
            ("b", JsonIntegerValue(2)),
        )
    )
    reordered = JsonObjectValue(
        (
            ("b", JsonIntegerValue(2)),
            ("a", JsonIntegerValue(1)),
        )
    )

    assert module.exact_typed_equal(first, reordered) is False


def test_nested_json_binary64_fails_closed() -> None:
    module = _module()

    first = JsonArrayValue(
        (JsonBinary64Value(0x3FF0000000000000),)
    )
    second = JsonArrayValue(
        (JsonBinary64Value(0x3FF0000000000000),)
    )

    with pytest.raises((TypeError, ValueError)):
        module.exact_typed_equal(first, second)


def test_ordered_sequence_equality_is_positional_and_kind_exact() -> None:
    module = _module()

    first = OrderedSequenceValue(
        ExecutionValueKind.INTEGER,
        (IntegerValue(1), IntegerValue(2), IntegerValue(1)),
    )
    same = OrderedSequenceValue(
        ExecutionValueKind.INTEGER,
        (IntegerValue(1), IntegerValue(2), IntegerValue(1)),
    )
    reordered = OrderedSequenceValue(
        ExecutionValueKind.INTEGER,
        (IntegerValue(2), IntegerValue(1), IntegerValue(1)),
    )
    different_kind = OrderedSequenceValue(
        ExecutionValueKind.UTF8_STRING,
        (
            Utf8StringValue("1"),
            Utf8StringValue("2"),
            Utf8StringValue("1"),
        ),
    )

    assert module.exact_typed_equal(first, same) is True
    assert module.exact_typed_equal(first, reordered) is False

    with pytest.raises((TypeError, ValueError)):
        module.exact_typed_equal(first, different_kind)


def test_row_equality_uses_exact_schema_order_values_and_nullable_null() -> None:
    module = _module()

    first_schema = _schema()
    equivalent_schema = _schema()

    first = RowValue(
        first_schema,
        (
            Utf8StringValue("candidate=a"),
            IntegerValue(10),
            None,
        ),
    )
    same = RowValue(
        equivalent_schema,
        (
            Utf8StringValue("candidate=a"),
            IntegerValue(10),
            None,
        ),
    )
    changed = RowValue(
        equivalent_schema,
        (
            Utf8StringValue("candidate=a"),
            IntegerValue(11),
            None,
        ),
    )

    assert first_schema is not equivalent_schema
    assert module.exact_typed_equal(first, same) is True
    assert module.exact_typed_equal(first, changed) is False


def test_row_binary64_cell_requires_owner_specific_policy() -> None:
    module = _module()

    schema = TableSchema(
        (
            TableField(
                FieldIdentity("source", "mean_r"),
                "mean_r",
                ExecutionValueKind.BINARY64,
                False,
            ),
        )
    )

    first = RowValue(
        schema,
        (Binary64Value(0x3FF0000000000000),),
    )
    second = RowValue(
        schema,
        (Binary64Value(0x3FF0000000000000),),
    )

    with pytest.raises((TypeError, ValueError)):
        module.exact_typed_equal(first, second)


def test_table_equality_is_exact_schema_and_ordered_rows() -> None:
    module = _module()

    first_schema = _schema()
    second_schema = _schema()

    first_a = RowValue(
        first_schema,
        (Utf8StringValue("a"), IntegerValue(1), None),
    )
    first_b = RowValue(
        first_schema,
        (Utf8StringValue("b"), IntegerValue(2), None),
    )
    second_a = RowValue(
        second_schema,
        (Utf8StringValue("a"), IntegerValue(1), None),
    )
    second_b = RowValue(
        second_schema,
        (Utf8StringValue("b"), IntegerValue(2), None),
    )

    first = TableValue(first_schema, (first_a, first_b, first_a))
    same = TableValue(second_schema, (second_a, second_b, second_a))
    reordered = TableValue(second_schema, (second_b, second_a, second_a))

    assert module.exact_typed_equal(first, same) is True
    assert module.exact_typed_equal(first, reordered) is False


def test_schema_difference_makes_row_and_table_unequal() -> None:
    module = _module()

    first_schema = _schema()
    changed_schema = TableSchema(
        (
            TableField(
                FieldIdentity("source", "candidate"),
                "candidate",
                ExecutionValueKind.UTF8_STRING,
                False,
            ),
            TableField(
                FieldIdentity("source", "count"),
                "count",
                ExecutionValueKind.INTEGER,
                False,
            ),
            TableField(
                FieldIdentity("other", "note"),
                "note",
                ExecutionValueKind.UTF8_STRING,
                True,
            ),
        )
    )

    first_row = RowValue(
        first_schema,
        (Utf8StringValue("a"), IntegerValue(1), None),
    )
    changed_row = RowValue(
        changed_schema,
        (Utf8StringValue("a"), IntegerValue(1), None),
    )

    assert module.exact_typed_equal(first_row, changed_row) is False

    first_table = TableValue(first_schema, (first_row,))
    changed_table = TableValue(changed_schema, (changed_row,))

    assert module.exact_typed_equal(first_table, changed_table) is False


def test_module_does_not_own_binary64_policy_or_execution_behavior() -> None:
    module = _module()

    prohibited = (
        "normalized_record",
        "signed_zero_policy",
        "mathematicalset",
        "groupedtable",
        "evaluate",
        "execute",
        "dispatch",
        "resource",
        "reconciliation",
    )

    public_names = tuple(name.lower() for name in module.__all__)
    assert all(
        token not in name
        for token in prohibited
        for name in public_names
    )
