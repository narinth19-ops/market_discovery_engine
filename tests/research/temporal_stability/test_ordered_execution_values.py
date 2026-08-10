from __future__ import annotations

from dataclasses import FrozenInstanceError, fields, is_dataclass
import importlib

import pytest

from src.research.temporal_stability.execution_values import (
    Binary64Value,
    BooleanValue,
    IntegerValue,
    JsonObjectValue,
    Utf8StringValue,
)
from src.research.temporal_stability.primitive_contract_domain import ExecutionValueKind


MODULE = "src.research.temporal_stability.ordered_execution_values"

PUBLIC_API = (
    "FieldIdentity",
    "OrderedSequenceValue",
    "RowValue",
    "TableField",
    "TableSchema",
    "TableValue",
)

FIELD_INVENTORIES = {
    "FieldIdentity": ("origin_alias", "origin_field_name"),
    "TableField": ("identity", "display_name", "value_kind", "nullable"),
    "TableSchema": ("fields",),
    "RowValue": ("schema", "values"),
    "TableValue": ("schema", "rows"),
    "OrderedSequenceValue": ("member_kind", "members"),
}


def _module():
    return importlib.import_module(MODULE)


def _schema(module):
    return module.TableSchema(
        (
            module.TableField(
                module.FieldIdentity("source_a", "candidate"),
                "candidate",
                ExecutionValueKind.UTF8_STRING,
                False,
            ),
            module.TableField(
                module.FieldIdentity("source_a", "count"),
                "count",
                ExecutionValueKind.INTEGER,
                False,
            ),
            module.TableField(
                module.FieldIdentity("source_a", "mean_r"),
                "mean_r",
                ExecutionValueKind.BINARY64,
                True,
            ),
        )
    )


def test_public_api_and_frozen_carrier_shapes_are_exact() -> None:
    module = _module()

    assert module.__all__ == PUBLIC_API

    for name, expected_fields in FIELD_INVENTORIES.items():
        carrier = getattr(module, name)
        assert is_dataclass(carrier)
        assert carrier.__dataclass_params__.frozen
        assert tuple(field.name for field in fields(carrier)) == expected_fields


def test_field_identity_requires_exact_utf8_components_without_normalization() -> None:
    module = _module()

    composed = module.FieldIdentity("src", "é")
    decomposed = module.FieldIdentity("src", "e\u0301")

    assert composed != decomposed

    for invalid in (
        ("", "field"),
        ("src", ""),
        (b"src", "field"),
        ("src", b"field"),
        ("\ud800", "field"),
    ):
        with pytest.raises((TypeError, ValueError)):
            module.FieldIdentity(*invalid)


def test_table_field_requires_exact_identity_kind_and_nullability() -> None:
    module = _module()
    identity = module.FieldIdentity("source", "value")

    field = module.TableField(
        identity,
        "value",
        ExecutionValueKind.INTEGER,
        False,
    )
    assert field.identity is identity

    with pytest.raises((TypeError, ValueError)):
        module.TableField(
            object(),
            "value",
            ExecutionValueKind.INTEGER,
            False,
        )
    with pytest.raises((TypeError, ValueError)):
        module.TableField(identity, "", ExecutionValueKind.INTEGER, False)
    with pytest.raises((TypeError, ValueError)):
        module.TableField(identity, "value", "INTEGER", False)
    with pytest.raises((TypeError, ValueError)):
        module.TableField(
            identity,
            "value",
            ExecutionValueKind.INTEGER,
            0,
        )


def test_table_schema_requires_exact_tuple_and_unique_field_identity_and_display_name() -> None:
    module = _module()

    first = module.TableField(
        module.FieldIdentity("source", "a"),
        "a",
        ExecutionValueKind.INTEGER,
        False,
    )
    second = module.TableField(
        module.FieldIdentity("source", "b"),
        "b",
        ExecutionValueKind.UTF8_STRING,
        False,
    )

    schema = module.TableSchema((first, second))
    assert schema.fields == (first, second)

    with pytest.raises((TypeError, ValueError)):
        module.TableSchema([first, second])

    with pytest.raises((TypeError, ValueError)):
        module.TableSchema((first, first))

    duplicate_display = module.TableField(
        module.FieldIdentity("other", "a"),
        "a",
        ExecutionValueKind.INTEGER,
        False,
    )
    with pytest.raises((TypeError, ValueError)):
        module.TableSchema((first, duplicate_display))


def test_table_schema_preserves_authoritative_field_order() -> None:
    module = _module()

    first = module.TableField(
        module.FieldIdentity("source", "a"),
        "a",
        ExecutionValueKind.INTEGER,
        False,
    )
    second = module.TableField(
        module.FieldIdentity("source", "b"),
        "b",
        ExecutionValueKind.INTEGER,
        False,
    )

    assert module.TableSchema((first, second)) != module.TableSchema(
        (second, first)
    )


def test_row_requires_exact_schema_width_and_kind_alignment() -> None:
    module = _module()
    schema = _schema(module)

    row = module.RowValue(
        schema,
        (
            Utf8StringValue("candidate=a"),
            IntegerValue(10),
            Binary64Value(0x3FF0000000000000),
        ),
    )

    assert row.schema is schema

    with pytest.raises((TypeError, ValueError)):
        module.RowValue(
            schema,
            (
                Utf8StringValue("candidate=a"),
                IntegerValue(10),
            ),
        )

    with pytest.raises((TypeError, ValueError)):
        module.RowValue(
            schema,
            (
                Utf8StringValue("candidate=a"),
                BooleanValue(True),
                Binary64Value(0x3FF0000000000000),
            ),
        )


def test_row_null_is_permitted_only_for_nullable_field() -> None:
    module = _module()
    schema = _schema(module)

    nullable = module.RowValue(
        schema,
        (
            Utf8StringValue("candidate=a"),
            IntegerValue(10),
            None,
        ),
    )
    assert nullable.values[-1] is None

    with pytest.raises((TypeError, ValueError)):
        module.RowValue(
            schema,
            (
                None,
                IntegerValue(10),
                None,
            ),
        )


def test_row_rejects_python_scalar_inference_and_wrong_json_tag() -> None:
    module = _module()
    schema = _schema(module)

    for bad_value in (
        "candidate=a",
        10,
        1.0,
        JsonObjectValue(()),
    ):
        values = (
            bad_value,
            IntegerValue(10),
            None,
        )
        with pytest.raises((TypeError, ValueError)):
            module.RowValue(schema, values)


def test_table_requires_exact_schema_and_rows_bound_to_same_schema_identity() -> None:
    module = _module()
    schema = _schema(module)

    first = module.RowValue(
        schema,
        (
            Utf8StringValue("a"),
            IntegerValue(1),
            None,
        ),
    )
    second = module.RowValue(
        schema,
        (
            Utf8StringValue("b"),
            IntegerValue(2),
            Binary64Value(0x4000000000000000),
        ),
    )

    table = module.TableValue(schema, (first, second))
    assert table.schema is schema
    assert table.rows == (first, second)

    equivalent_but_distinct_schema = _schema(module)
    rebuilt_row = module.RowValue(
        equivalent_but_distinct_schema,
        (
            Utf8StringValue("a"),
            IntegerValue(1),
            None,
        ),
    )

    with pytest.raises((TypeError, ValueError)):
        module.TableValue(schema, (rebuilt_row,))


def test_table_preserves_row_order_and_duplicate_rows() -> None:
    module = _module()
    schema = _schema(module)

    first = module.RowValue(
        schema,
        (Utf8StringValue("a"), IntegerValue(1), None),
    )
    second = module.RowValue(
        schema,
        (Utf8StringValue("b"), IntegerValue(2), None),
    )

    ordered = module.TableValue(schema, (first, second, first))
    reordered = module.TableValue(schema, (second, first, first))

    assert ordered.rows == (first, second, first)
    assert ordered != reordered


def test_ordered_sequence_requires_exact_homogeneous_member_kind() -> None:
    module = _module()

    sequence = module.OrderedSequenceValue(
        ExecutionValueKind.INTEGER,
        (
            IntegerValue(1),
            IntegerValue(2),
            IntegerValue(1),
        ),
    )

    assert sequence.members == (
        IntegerValue(1),
        IntegerValue(2),
        IntegerValue(1),
    )

    with pytest.raises((TypeError, ValueError)):
        module.OrderedSequenceValue(
            ExecutionValueKind.INTEGER,
            (
                IntegerValue(1),
                BooleanValue(True),
            ),
        )

    with pytest.raises((TypeError, ValueError)):
        module.OrderedSequenceValue("INTEGER", (IntegerValue(1),))

    with pytest.raises((TypeError, ValueError)):
        module.OrderedSequenceValue(
            ExecutionValueKind.INTEGER,
            [IntegerValue(1)],
        )


def test_ordered_sequence_preserves_order_and_duplicates() -> None:
    module = _module()

    first = module.OrderedSequenceValue(
        ExecutionValueKind.UTF8_STRING,
        (
            Utf8StringValue("a"),
            Utf8StringValue("b"),
            Utf8StringValue("a"),
        ),
    )
    second = module.OrderedSequenceValue(
        ExecutionValueKind.UTF8_STRING,
        (
            Utf8StringValue("b"),
            Utf8StringValue("a"),
            Utf8StringValue("a"),
        ),
    )

    assert first != second


def test_structural_values_are_deeply_immutable() -> None:
    module = _module()
    schema = _schema(module)
    row = module.RowValue(
        schema,
        (
            Utf8StringValue("a"),
            IntegerValue(1),
            None,
        ),
    )
    table = module.TableValue(schema, (row,))

    with pytest.raises(FrozenInstanceError):
        table.rows = ()

    with pytest.raises(FrozenInstanceError):
        schema.fields = ()


def test_module_does_not_define_equality_dependent_or_execution_behaviors() -> None:
    module = _module()

    prohibited_public_names = (
        "MathematicalSetValue",
        "GroupedTableValue",
        "evaluate",
        "execute",
        "dispatch",
        "primitive",
        "resource",
        "reconciliation",
    )

    assert all(
        token.lower() not in name.lower()
        for token in prohibited_public_names
        for name in module.__all__
    )
