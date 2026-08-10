from __future__ import annotations

from dataclasses import FrozenInstanceError, fields, is_dataclass
import importlib

import pytest

from src.research.temporal_stability.execution_values import (
    IntegerValue,
    Utf8StringValue,
)
from src.research.temporal_stability.ordered_execution_values import (
    FieldIdentity,
    RowValue,
    TableField,
    TableSchema,
)
from src.research.temporal_stability.primitive_contract_domain import (
    ExecutionValueKind,
)


MODULE = "src.research.temporal_stability.grouped_execution_values"

PUBLIC_API = (
    "GroupedTableGroup",
    "GroupedTableValue",
)

FIELD_INVENTORIES = {
    "GroupedTableGroup": (
        "exact_typed_key_tuple",
        "ordered_source_members",
    ),
    "GroupedTableValue": (
        "source_schema",
        "ordered_key_fields",
        "ordered_groups",
    ),
}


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
                FieldIdentity("source", "year"),
                "year",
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


def _row(
    schema: TableSchema,
    candidate: str,
    year: int,
    note: str | None,
) -> RowValue:
    return RowValue(
        schema,
        (
            Utf8StringValue(candidate),
            IntegerValue(year),
            None if note is None else Utf8StringValue(note),
        ),
    )


def test_public_api_and_frozen_carrier_shapes_are_exact() -> None:
    module = _module()

    assert module.__all__ == PUBLIC_API

    for name, expected_fields in FIELD_INVENTORIES.items():
        carrier = getattr(module, name)
        assert is_dataclass(carrier)
        assert carrier.__dataclass_params__.frozen
        assert tuple(field.name for field in fields(carrier)) == expected_fields


def test_group_requires_exact_tuple_key_and_exact_tuple_members() -> None:
    module = _module()
    schema = _schema()
    row = _row(schema, "a", 2024, None)

    group = module.GroupedTableGroup(
        (Utf8StringValue("a"),),
        (row,),
    )

    assert type(group.exact_typed_key_tuple) is tuple
    assert type(group.ordered_source_members) is tuple

    with pytest.raises((TypeError, ValueError)):
        module.GroupedTableGroup(
            [Utf8StringValue("a")],
            (row,),
        )

    with pytest.raises((TypeError, ValueError)):
        module.GroupedTableGroup(
            (Utf8StringValue("a"),),
            [row],
        )


def test_group_members_must_be_exact_row_values() -> None:
    module = _module()

    with pytest.raises((TypeError, ValueError)):
        module.GroupedTableGroup(
            (Utf8StringValue("a"),),
            ("not-a-row",),
        )


def test_group_preserves_member_order_and_duplicate_rows() -> None:
    module = _module()
    schema = _schema()
    first = _row(schema, "a", 2024, "x")
    second = _row(schema, "a", 2025, "y")

    group = module.GroupedTableGroup(
        (Utf8StringValue("a"),),
        (first, second, first),
    )

    assert group.ordered_source_members == (first, second, first)


def test_grouped_table_requires_exact_schema_fields_and_groups_tuples() -> None:
    module = _module()
    schema = _schema()
    key_field = schema.fields[0]
    row = _row(schema, "a", 2024, None)
    group = module.GroupedTableGroup(
        (Utf8StringValue("a"),),
        (row,),
    )

    value = module.GroupedTableValue(
        schema,
        (key_field,),
        (group,),
    )

    assert value.source_schema is schema

    with pytest.raises((TypeError, ValueError)):
        module.GroupedTableValue(
            schema,
            [key_field],
            (group,),
        )

    with pytest.raises((TypeError, ValueError)):
        module.GroupedTableValue(
            schema,
            (key_field,),
            [group],
        )


def test_ordered_key_fields_must_be_exact_source_schema_field_objects() -> None:
    module = _module()
    schema = _schema()
    row = _row(schema, "a", 2024, None)
    group = module.GroupedTableGroup(
        (Utf8StringValue("a"),),
        (row,),
    )

    reconstructed_equal_field = TableField(
        FieldIdentity("source", "candidate"),
        "candidate",
        ExecutionValueKind.UTF8_STRING,
        False,
    )

    assert reconstructed_equal_field == schema.fields[0]
    assert reconstructed_equal_field is not schema.fields[0]

    with pytest.raises((TypeError, ValueError)):
        module.GroupedTableValue(
            schema,
            (reconstructed_equal_field,),
            (group,),
        )


def test_ordered_key_fields_are_ordered_unique_source_schema_fields() -> None:
    module = _module()
    schema = _schema()

    with pytest.raises((TypeError, ValueError)):
        module.GroupedTableValue(
            schema,
            (schema.fields[0], schema.fields[0]),
            (),
        )

    value = module.GroupedTableValue(
        schema,
        (schema.fields[1], schema.fields[0]),
        (),
    )

    assert value.ordered_key_fields == (
        schema.fields[1],
        schema.fields[0],
    )


def test_group_key_width_must_match_ordered_key_fields() -> None:
    module = _module()
    schema = _schema()
    row = _row(schema, "a", 2024, None)

    group = module.GroupedTableGroup(
        (
            Utf8StringValue("a"),
            IntegerValue(2024),
        ),
        (row,),
    )

    with pytest.raises((TypeError, ValueError)):
        module.GroupedTableValue(
            schema,
            (schema.fields[0],),
            (group,),
        )


def test_group_key_values_must_match_exact_declared_kinds() -> None:
    module = _module()
    schema = _schema()
    row = _row(schema, "a", 2024, None)

    wrong_key = module.GroupedTableGroup(
        (IntegerValue(1),),
        (row,),
    )

    with pytest.raises((TypeError, ValueError)):
        module.GroupedTableValue(
            schema,
            (schema.fields[0],),
            (wrong_key,),
        )


def test_null_key_is_structurally_allowed_for_nullable_key_field() -> None:
    module = _module()
    schema = _schema()
    row = _row(schema, "a", 2024, None)

    group = module.GroupedTableGroup(
        (None,),
        (row,),
    )

    value = module.GroupedTableValue(
        schema,
        (schema.fields[2],),
        (group,),
    )

    assert value.ordered_groups == (group,)


def test_null_key_is_rejected_for_nonnullable_key_field() -> None:
    module = _module()
    schema = _schema()
    row = _row(schema, "a", 2024, None)

    group = module.GroupedTableGroup(
        (None,),
        (row,),
    )

    with pytest.raises((TypeError, ValueError)):
        module.GroupedTableValue(
            schema,
            (schema.fields[0],),
            (group,),
        )


def test_group_members_must_bind_to_exact_source_schema_object() -> None:
    module = _module()
    schema = _schema()

    equal_schema = _schema()
    assert equal_schema == schema
    assert equal_schema is not schema

    foreign_row = _row(equal_schema, "a", 2024, None)
    group = module.GroupedTableGroup(
        (Utf8StringValue("a"),),
        (foreign_row,),
    )

    with pytest.raises((TypeError, ValueError)):
        module.GroupedTableValue(
            schema,
            (schema.fields[0],),
            (group,),
        )


def test_grouped_table_does_not_validate_member_key_equality() -> None:
    module = _module()
    schema = _schema()

    first = _row(schema, "a", 2024, None)
    second = _row(schema, "b", 2025, None)

    group = module.GroupedTableGroup(
        (Utf8StringValue("a"),),
        (first, second),
    )

    value = module.GroupedTableValue(
        schema,
        (schema.fields[0],),
        (group,),
    )

    assert value.ordered_groups == (group,)


def test_multi_field_group_key_uses_declared_key_field_order() -> None:
    module = _module()
    schema = _schema()
    row = _row(schema, "a", 2024, None)

    group = module.GroupedTableGroup(
        (
            IntegerValue(2024),
            Utf8StringValue("a"),
        ),
        (row,),
    )

    value = module.GroupedTableValue(
        schema,
        (
            schema.fields[1],
            schema.fields[0],
        ),
        (group,),
    )

    assert value.ordered_groups == (group,)


def test_group_order_is_preserved_without_sorting_or_regrouping() -> None:
    module = _module()
    schema = _schema()

    first_row = _row(schema, "b", 2024, None)
    second_row = _row(schema, "a", 2025, None)

    first = module.GroupedTableGroup(
        (Utf8StringValue("b"),),
        (first_row,),
    )
    second = module.GroupedTableGroup(
        (Utf8StringValue("a"),),
        (second_row,),
    )

    value = module.GroupedTableValue(
        schema,
        (schema.fields[0],),
        (first, second),
    )

    assert value.ordered_groups == (first, second)


def test_empty_grouped_table_is_structurally_valid_with_resolved_keys() -> None:
    module = _module()
    schema = _schema()

    value = module.GroupedTableValue(
        schema,
        (schema.fields[0],),
        (),
    )

    assert value.ordered_groups == ()


def test_structural_values_are_deeply_immutable() -> None:
    module = _module()
    schema = _schema()
    row = _row(schema, "a", 2024, None)
    group = module.GroupedTableGroup(
        (Utf8StringValue("a"),),
        (row,),
    )
    value = module.GroupedTableValue(
        schema,
        (schema.fields[0],),
        (group,),
    )

    with pytest.raises(FrozenInstanceError):
        group.ordered_source_members = ()

    with pytest.raises(FrozenInstanceError):
        value.ordered_groups = ()


def test_module_has_no_grouping_algorithm_equality_or_execution_behavior() -> None:
    module = _module()

    prohibited = (
        "group_table",
        "typed_equal",
        "binary64_equal",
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
