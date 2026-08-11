"""RED contract for immutable A7 mathematical-set execution values."""

from dataclasses import FrozenInstanceError

import pytest

from src.research.temporal_stability.execution_values import (
    IntegerValue,
    Sha256HexValue,
    Utf8StringValue,
)
from src.research.temporal_stability.mathematical_set_execution_values import (
    MathematicalSetValue,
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


def test_mathematical_set_execution_value_boundary_exists() -> None:
    assert MathematicalSetValue is not None


def _schema(
    *fields: tuple[str, ExecutionValueKind],
) -> TableSchema:
    return TableSchema(
        tuple(
            TableField(
                FieldIdentity("projected", name),
                name,
                kind,
                False,
            )
            for name, kind in fields
        )
    )


def test_candidate_members_use_canonical_utf8_byte_order() -> None:
    schema = _schema(("candidate", ExecutionValueKind.UTF8_STRING))
    later = RowValue(schema, (Utf8StringValue("z"),))
    earlier = RowValue(schema, (Utf8StringValue("a"),))

    value = MathematicalSetValue(
        ExecutionValueKind.ROW,
        schema,
        (later, earlier),
    )

    assert value.members == (earlier, later)


def test_group_members_use_exact_sha256_identity_byte_order() -> None:
    schema = _schema(
        ("group_identity_sha256", ExecutionValueKind.SHA256_HEX),
    )
    later = RowValue(schema, (Sha256HexValue("ff" * 32),))
    earlier = RowValue(schema, (Sha256HexValue("00" * 32),))

    value = MathematicalSetValue(
        ExecutionValueKind.ROW,
        schema,
        (later, earlier),
    )

    assert value.members == (earlier, later)


def test_candidate_year_members_use_tuple_order() -> None:
    schema = _schema(
        ("candidate", ExecutionValueKind.UTF8_STRING),
        ("test_year", ExecutionValueKind.INTEGER),
    )
    rows = (
        RowValue(schema, (Utf8StringValue("b"), IntegerValue(2016))),
        RowValue(schema, (Utf8StringValue("a"), IntegerValue(2017))),
        RowValue(schema, (Utf8StringValue("a"), IntegerValue(2016))),
    )

    value = MathematicalSetValue(
        ExecutionValueKind.ROW,
        schema,
        rows,
    )

    assert tuple(
        (row.values[0].value, row.values[1].value)
        for row in value.members
    ) == (("a", 2016), ("a", 2017), ("b", 2016))


def test_exact_duplicate_members_collapse() -> None:
    schema = _schema(("candidate", ExecutionValueKind.UTF8_STRING))
    row = RowValue(schema, (Utf8StringValue("a"),))

    value = MathematicalSetValue(
        ExecutionValueKind.ROW,
        schema,
        (row, row),
    )

    assert value.members == (row,)

def test_empty_set_retains_exact_member_schema() -> None:
    schema = _schema(("candidate", ExecutionValueKind.UTF8_STRING))

    value = MathematicalSetValue(
        ExecutionValueKind.ROW,
        schema,
        (),
    )

    assert value.member_kind is ExecutionValueKind.ROW
    assert value.member_schema is schema
    assert value.members == ()


def test_member_must_bind_to_exact_schema_object() -> None:
    schema = _schema(("candidate", ExecutionValueKind.UTF8_STRING))
    equivalent = _schema(("candidate", ExecutionValueKind.UTF8_STRING))
    row = RowValue(equivalent, (Utf8StringValue("a"),))

    with pytest.raises(ValueError):
        MathematicalSetValue(
            ExecutionValueKind.ROW,
            schema,
            (row,),
        )


def test_only_authority_closed_row_specializations_are_accepted() -> None:
    unsupported = _schema(("other", ExecutionValueKind.INTEGER))
    row = RowValue(unsupported, (IntegerValue(1),))

    with pytest.raises(ValueError):
        MathematicalSetValue(
            ExecutionValueKind.ROW,
            unsupported,
            (row,),
        )


def test_mathematical_set_is_deeply_immutable() -> None:
    schema = _schema(("candidate", ExecutionValueKind.UTF8_STRING))
    value = MathematicalSetValue(
        ExecutionValueKind.ROW,
        schema,
        (),
    )

    with pytest.raises(FrozenInstanceError):
        value.members = ()
