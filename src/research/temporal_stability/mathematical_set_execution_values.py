"""Immutable mathematical-set runtime values for A7 execution."""

from __future__ import annotations

from dataclasses import dataclass

from src.research.temporal_stability.execution_values import (
    IntegerValue,
    Sha256HexValue,
    Utf8StringValue,
)
from src.research.temporal_stability.ordered_execution_values import (
    RowValue,
    TableSchema,
)
from src.research.temporal_stability.primitive_contract_domain import (
    ExecutionValueKind,
)


__all__ = ("MathematicalSetValue",)


_CANDIDATE_FIELD_NAMES = frozenset(
    {
        "candidate",
        "child_candidate",
    }
)

_GROUP_FIELD_NAMES = frozenset(
    {
        "group_identity_sha256",
        "members.group_identity_sha256",
    }
)


def _require_closed_row_specialization(
    schema: TableSchema,
) -> str:
    fields = schema.fields
    names = tuple(field.display_name for field in fields)
    kinds = tuple(field.value_kind for field in fields)
    nullable = tuple(field.nullable for field in fields)

    if (
        len(fields) == 1
        and names[0] in _CANDIDATE_FIELD_NAMES
        and kinds == (ExecutionValueKind.UTF8_STRING,)
        and nullable == (False,)
    ):
        return "ROW<CANDIDATE>"

    if (
        len(fields) == 1
        and names[0] in _GROUP_FIELD_NAMES
        and kinds == (ExecutionValueKind.SHA256_HEX,)
        and nullable == (False,)
    ):
        return "ROW<GROUP>"

    if (
        names == ("candidate", "test_year")
        and kinds
        == (
            ExecutionValueKind.UTF8_STRING,
            ExecutionValueKind.INTEGER,
        )
        and nullable == (False, False)
    ):
        return "ROW<CANDIDATE,TEST_YEAR>"

    raise ValueError(
        "member schema is outside the closed mathematical-set "
        "specialization inventory"
    )


def _canonical_key(
    row: RowValue,
    specialization: str,
) -> object:
    if specialization == "ROW<CANDIDATE>":
        value = row.values[0]
        if type(value) is not Utf8StringValue:
            raise TypeError("candidate member has an invalid carrier")
        return value.value.encode("utf-8")

    if specialization == "ROW<GROUP>":
        value = row.values[0]
        if type(value) is not Sha256HexValue:
            raise TypeError("group member has an invalid carrier")
        return bytes.fromhex(value.value)

    candidate, year = row.values
    if (
        type(candidate) is not Utf8StringValue
        or type(year) is not IntegerValue
    ):
        raise TypeError("candidate-year member has invalid carriers")
    return candidate.value.encode("utf-8"), year.value


@dataclass(frozen=True)
class MathematicalSetValue:
    member_kind: ExecutionValueKind
    member_schema: TableSchema
    members: tuple[RowValue, ...]

    def __post_init__(self) -> None:
        if type(self.member_kind) is not ExecutionValueKind:
            raise TypeError(
                "member_kind must be an exact ExecutionValueKind"
            )
        if self.member_kind is not ExecutionValueKind.ROW:
            raise ValueError(
                "only authority-closed row mathematical sets are supported"
            )
        if type(self.member_schema) is not TableSchema:
            raise TypeError(
                "member_schema must be an exact TableSchema"
            )
        if type(self.members) is not tuple:
            raise TypeError("members must be an exact tuple")
        if any(type(member) is not RowValue for member in self.members):
            raise TypeError(
                "members must contain exact RowValue values"
            )
        if any(
            member.schema is not self.member_schema
            for member in self.members
        ):
            raise ValueError(
                "every member must bind to the exact member schema object"
            )

        specialization = _require_closed_row_specialization(
            self.member_schema
        )
        ordered = sorted(
            self.members,
            key=lambda member: _canonical_key(
                member,
                specialization,
            ),
        )
        unique: list[RowValue] = []
        for member in ordered:
            if not unique or member != unique[-1]:
                unique.append(member)

        object.__setattr__(self, "members", tuple(unique))
