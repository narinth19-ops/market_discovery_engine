from __future__ import annotations

from dataclasses import replace
import hashlib
import struct

import pytest

from src.research.analysis.contextual_non_binding import (
    ContextualClassifierConfiguration,
    ContextualMechanismClassifier,
)
from src.research.analysis.contextual_relaxation_domain import (
    ContextualStudyEdge,
    MECHANISMS,
    ObservationPartitionIdentity,
    RelaxationAccountingRecord,
)


YEARS = tuple(range(2016, 2027))
EDGE_HASH = "sha256:" + "a" * 64
PARENT_HASH = "sha256:" + "b" * 64
CHILD_HASH = "sha256:" + "c" * 64
EMPTY_SET_HASH = (
    "sha256:"
    + hashlib.sha256(
        b"MDE-OBSERVATION-IDENTITY-SET\0"
        + struct.pack(">Q", 0)
    ).hexdigest()
)


def _sha(character: str) -> str:
    return "sha256:" + character * 64


def _edge(value: str = "below") -> ContextualStudyEdge:
    return ContextualStudyEdge(
        edge_ordinal=0,
        child_candidate=(
            f"pdh_distance_bucket={value}__session=London"
            "__weekday=Monday"
        ),
        parent_candidate="session=London__weekday=Monday",
        removed_property_name="pdh_distance_bucket",
        removed_property_value=value,
        edge_identity_hash=EDGE_HASH,
        relaxation_predicates=("session", "weekday"),
    )


def _configuration() -> ContextualClassifierConfiguration:
    return ContextualClassifierConfiguration(
        expected_years=YEARS,
        partition_identities=tuple(
            ObservationPartitionIdentity(
                test_year=year,
                row_count=100,
                sha256=_sha(format(year - 2015, "x")),
            )
            for year in YEARS
        ),
        boundary_identities=tuple(
            (year, _sha(format(year - 2014, "x")))
            for year in YEARS
        ),
    )


def _records(
    *,
    added: tuple[int, int] = (0, 0),
    violations: tuple[int, int] = (0, 0),
    overlap: int = 0,
    states: tuple[tuple[int, int, int], ...] | None = None,
    exact: tuple[tuple[int, int], ...] | None = None,
) -> tuple[RelaxationAccountingRecord, ...]:
    config = _configuration()
    records = []
    for year_index, year in enumerate(YEARS):
        for ordinal in (0, 1):
            added_count = added[ordinal]
            violation_count = violations[ordinal]
            below, near, above = (
                states[ordinal]
                if states is not None
                else (added_count - violation_count, violation_count, 0)
            )
            negative, positive = (
                exact[ordinal] if exact is not None else (0, 0)
            )
            witness_hash = (
                EMPTY_SET_HASH
                if violation_count == 0
                else _sha("d" if ordinal == 0 else "e")
            )
            intersection_hash = (
                EMPTY_SET_HASH if overlap == 0 else _sha("f")
            )
            partition = config.partition_identities[year_index]
            records.append(
                RelaxationAccountingRecord(
                    edge_identity_hash=EDGE_HASH,
                    test_year=year,
                    relaxation_ordinal=ordinal,
                    predicate_name=("session", "weekday")[ordinal],
                    predicate_value=("London", "Monday")[ordinal],
                    partition_identity=partition,
                    boundary_identity=dict(
                        config.boundary_identities
                    )[year],
                    parent_mask_identity_sha256=PARENT_HASH,
                    child_mask_identity_sha256=CHILD_HASH,
                    relaxed_mask_identity_sha256=_sha(
                        "1" if ordinal == 0 else "2"
                    ),
                    violation_witness_identity_sha256=witness_hash,
                    violation_witness_identity_count=violation_count,
                    witness_overlap_count=overlap,
                    witness_intersection_identity_sha256=intersection_hash,
                    parent_support=10,
                    child_support=10,
                    relaxed_support=10 + added_count,
                    added_support=added_count,
                    removed_support=0,
                    parent_satisfaction_count=10,
                    parent_violation_count=0,
                    relaxed_satisfaction_count=(
                        10 + added_count - violation_count
                    ),
                    relaxed_violation_count=violation_count,
                    added_satisfaction_count=(
                        added_count - violation_count
                    ),
                    added_violation_count=violation_count,
                    support_delta=added_count,
                    support_delta_fraction=(
                        added_count / (10 + added_count)
                    ),
                    exact_negative_half_count=negative,
                    exact_positive_half_count=positive,
                    below_count=below,
                    near_count=near,
                    above_count=above,
                    null_count=0,
                    unresolved_count=0,
                    warmup_count=0,
                    duplicate_count=0,
                    partition_duplicate_identity_count=0,
                    off_parent_support=added_count,
                    ordered_observation_identity_sha256=_sha("3"),
                    evidence_status="Complete",
                    failure_reason=None,
                )
            )
    return tuple(records)


def _classify(
    records: tuple[RelaxationAccountingRecord, ...],
    *,
    edge: ContextualStudyEdge | None = None,
):
    return ContextualMechanismClassifier(
        _configuration()
    ).classify(edge=edge or _edge(), records=records)


@pytest.mark.parametrize(
    ("records", "edge", "expected"),
    [
        (_records(), _edge(), "Data-support absence"),
        (_records(added=(2, 1)), _edge(), "Contextual non-binding"),
        (
            _records(
                added=(1, 1),
                violations=(1, 1),
                states=((0, 1, 0), (0, 1, 0)),
                exact=((0, 1), (0, 1)),
            ),
            _edge("below"),
            "Boundary exclusion",
        ),
        (
            _records(
                added=(1, 1),
                violations=(1, 0),
                states=((0, 1, 0), (1, 0, 0)),
            ),
            _edge(),
            "Support restriction",
        ),
        (
            _records(
                added=(1, 1),
                violations=(1, 1),
                states=((0, 1, 0), (0, 1, 0)),
            ),
            _edge(),
            "Feature-geometry interaction",
        ),
        (
            _records(
                added=(1, 1),
                violations=(1, 1),
                states=((0, 0, 1), (0, 1, 0)),
            ),
            _edge(),
            "Context interaction",
        ),
        (
            _records(
                added=(1, 1),
                violations=(1, 1),
                overlap=1,
                states=((0, 0, 1), (0, 1, 0)),
            ),
            _edge(),
            "Mixed mechanism",
        ),
    ],
)
def test_classifies_complete_edges_by_frozen_priority(
    records,
    edge,
    expected,
) -> None:
    result = _classify(records, edge=edge)

    assert result.mechanism == expected
    assert result.mechanism_identified
    assert result.reason is None
    assert result.expected_record_count == 22
    assert result.observed_record_count == 22


@pytest.mark.parametrize(
    ("mutate", "reason"),
    [
        (lambda rows: rows[:-2], "incomplete_record_keys"),
        (
            lambda rows: tuple(
                replace(row, relaxation_ordinal=0)
                if index == 1
                else row
                for index, row in enumerate(rows)
            ),
            "duplicate_record_key",
        ),
        (
            lambda rows: tuple(
                replace(row, parent_mask_identity_sha256=_sha("9"))
                if index == 1
                else row
                for index, row in enumerate(rows)
            ),
            "inconsistent_parent_baseline",
        ),
        (
            lambda rows: tuple(
                replace(row, child_mask_identity_sha256=_sha("9"))
                if index == 1
                else row
                for index, row in enumerate(rows)
            ),
            "inconsistent_child_baseline",
        ),
        (
            lambda rows: tuple(
                replace(
                    row,
                    partition_identity=ObservationPartitionIdentity(
                        test_year=row.test_year,
                        row_count=100,
                        sha256=_sha("9"),
                    ),
                )
                if index == 0
                else row
                for index, row in enumerate(rows)
            ),
            "partition_identity_mismatch",
        ),
        (
            lambda rows: tuple(
                replace(row, boundary_identity=_sha("9"))
                if index == 0
                else row
                for index, row in enumerate(rows)
            ),
            "boundary_identity_mismatch",
        ),
        (
            lambda rows: tuple(
                replace(row, partition_duplicate_identity_count=1)
                if index == 0
                else row
                for index, row in enumerate(rows)
            ),
            "duplicate_observation_identity",
        ),
        (
            lambda rows: tuple(
                replace(row, null_count=1)
                if index == 0
                else row
                for index, row in enumerate(rows)
            ),
            "prohibited_null_or_unresolved_evidence",
        ),
        (
            lambda rows: tuple(
                replace(
                    row,
                    evidence_status="Invalid",
                    failure_reason="fixture failure",
                )
                if index == 0
                else row
                for index, row in enumerate(rows)
            ),
            "invalid_accounting_evidence",
        ),
    ],
)
def test_incomplete_or_contradictory_evidence_fails_closed(
    mutate,
    reason,
) -> None:
    result = _classify(mutate(_records()))

    assert result.mechanism == "Unresolved"
    assert not result.mechanism_identified
    assert result.reason == reason


def test_rejects_invalid_intersection_evidence_before_rule_matching() -> None:
    rows = _records(
        added=(1, 1),
        violations=(1, 1),
        states=((0, 0, 1), (0, 1, 0)),
    )
    rows = tuple(
        replace(
            row,
            witness_intersection_identity_sha256=_sha("f"),
        )
        if row.test_year == YEARS[0]
        else row
        for row in rows
    )

    result = _classify(rows)

    assert result.mechanism == "Unresolved"
    assert result.reason == "invalid_intersection_evidence"


def test_classification_is_order_invariant_repeatable_and_non_mutating() -> None:
    records = _records(
        added=(1, 1),
        violations=(1, 1),
        states=((0, 0, 1), (0, 1, 0)),
    )
    snapshot = tuple(records)

    first = _classify(records)
    second = _classify(tuple(reversed(records)))

    assert first == second
    assert records == snapshot
    assert tuple(MECHANISMS) == (
        "Unresolved",
        "Data-support absence",
        "Contextual non-binding",
        "Boundary exclusion",
        "Support restriction",
        "Feature-geometry interaction",
        "Context interaction",
        "Mixed mechanism",
    )
