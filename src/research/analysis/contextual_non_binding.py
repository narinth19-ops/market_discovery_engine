from __future__ import annotations

from dataclasses import dataclass
import hashlib
import struct

from src.research.analysis.contextual_relaxation_domain import (
    ContextualStudyEdge,
    EdgeMechanismClassification,
    ObservationPartitionIdentity,
    RelaxationAccountingRecord,
)


_EMPTY_IDENTITY = (
    "sha256:"
    + hashlib.sha256(
        b"MDE-OBSERVATION-IDENTITY-SET\0"
        + struct.pack(">Q", 0)
    ).hexdigest()
)


@dataclass(frozen=True)
class ContextualClassifierConfiguration:
    expected_years: tuple[int, ...]
    partition_identities: tuple[ObservationPartitionIdentity, ...]
    boundary_identities: tuple[tuple[int, str], ...]

    def __post_init__(self) -> None:
        if (
            self.expected_years != tuple(range(2016, 2027))
            or len(set(self.expected_years)) != len(self.expected_years)
        ):
            raise ValueError(
                "expected_years must be exactly 2016 through 2026"
            )
        partition_years = tuple(
            identity.test_year for identity in self.partition_identities
        )
        boundary_years = tuple(
            year for year, _ in self.boundary_identities
        )
        if (
            partition_years != self.expected_years
            or boundary_years != self.expected_years
        ):
            raise ValueError(
                "expected identities must cover each expected year "
                "in chronological order"
            )


class ContextualMechanismClassifier:
    def __init__(
        self,
        configuration: ContextualClassifierConfiguration,
    ) -> None:
        self._configuration = configuration

    def classify(
        self,
        *,
        edge: ContextualStudyEdge,
        records: tuple[RelaxationAccountingRecord, ...],
    ) -> EdgeMechanismClassification:
        ordered = tuple(
            sorted(
                records,
                key=lambda record: (
                    record.test_year,
                    record.relaxation_ordinal,
                ),
            )
        )
        failure = self._contract_failure(edge, ordered)
        if failure is not None:
            return self._result(
                edge=edge,
                observed=len(records),
                mechanism="Unresolved",
                reason=failure,
            )

        totals = {
            ordinal: sum(
                record.violation_witness_identity_count
                for record in ordered
                if record.relaxation_ordinal == ordinal
            )
            for ordinal in (0, 1)
        }
        total_added = sum(record.added_support for record in ordered)
        total_violations = sum(totals.values())

        if total_added == 0:
            mechanism = "Data-support absence"
        elif total_violations == 0:
            mechanism = "Contextual non-binding"
        elif self._all_witnesses_are_boundaries(edge, ordered):
            mechanism = "Boundary exclusion"
        elif (totals[0] > 0) != (totals[1] > 0):
            mechanism = "Support restriction"
        elif self._one_adjacent_state(edge, ordered, totals):
            mechanism = "Feature-geometry interaction"
        elif (
            totals[0] > 0
            and totals[1] > 0
            and all(
                record.witness_overlap_count == 0
                for record in ordered
            )
        ):
            mechanism = "Context interaction"
        else:
            mechanism = "Mixed mechanism"
        return self._result(
            edge=edge,
            observed=len(records),
            mechanism=mechanism,
            reason=None,
        )

    def _contract_failure(
        self,
        edge: ContextualStudyEdge,
        records: tuple[RelaxationAccountingRecord, ...],
    ) -> str | None:
        expected_keys = {
            (year, ordinal)
            for year in self._configuration.expected_years
            for ordinal in (0, 1)
        }
        keys = [
            (record.test_year, record.relaxation_ordinal)
            for record in records
        ]
        if len(keys) != len(set(keys)):
            return "duplicate_record_key"
        if set(keys) != expected_keys:
            return "incomplete_record_keys"
        if any(
            record.edge_identity_hash != edge.edge_identity_hash
            for record in records
        ):
            return "inconsistent_edge_identity"
        expected_predicates = dict(
            enumerate(edge.relaxation_predicates)
        )
        if any(
            expected_predicates.get(record.relaxation_ordinal)
            != record.predicate_name
            for record in records
        ):
            return "inconsistent_relaxation_identity"

        partitions = {
            identity.test_year: identity
            for identity in self._configuration.partition_identities
        }
        boundaries = dict(self._configuration.boundary_identities)
        if any(
            record.partition_identity
            != partitions[record.test_year]
            for record in records
        ):
            return "partition_identity_mismatch"
        if any(
            record.boundary_identity != boundaries[record.test_year]
            for record in records
        ):
            return "boundary_identity_mismatch"
        if any(
            record.evidence_status != "Complete"
            or record.failure_reason is not None
            for record in records
        ):
            return "invalid_accounting_evidence"
        if any(
            record.partition_duplicate_identity_count
            or record.duplicate_count
            for record in records
        ):
            return "duplicate_observation_identity"
        if any(
            record.null_count or record.unresolved_count
            for record in records
        ):
            return "prohibited_null_or_unresolved_evidence"

        by_year = {
            year: tuple(
                record
                for record in records
                if record.test_year == year
            )
            for year in self._configuration.expected_years
        }
        if any(
            pair[0].parent_support != pair[1].parent_support
            or pair[0].parent_mask_identity_sha256
            != pair[1].parent_mask_identity_sha256
            for pair in by_year.values()
        ):
            return "inconsistent_parent_baseline"
        if any(
            pair[0].child_support != pair[1].child_support
            or pair[0].child_mask_identity_sha256
            != pair[1].child_mask_identity_sha256
            for pair in by_year.values()
        ):
            return "inconsistent_child_baseline"
        for record in records:
            if not self._counts_reconcile(edge, record):
                return "invalid_accounting_counts"
        for pair in by_year.values():
            if not self._intersection_reconciles(pair):
                return "invalid_intersection_evidence"
        return None

    @staticmethod
    def _counts_reconcile(
        edge: ContextualStudyEdge,
        record: RelaxationAccountingRecord,
    ) -> bool:
        return (
            record.removed_support == 0
            and record.relaxed_support
            == record.parent_support + record.added_support
            and record.support_delta == record.added_support
            and record.off_parent_support == record.added_support
            and record.added_satisfaction_count
            + record.added_violation_count
            == record.added_support
            and record.relaxed_satisfaction_count
            == record.parent_satisfaction_count
            + record.added_satisfaction_count
            and record.relaxed_violation_count
            == record.parent_violation_count
            + record.added_violation_count
            and record.violation_witness_identity_count
            == record.added_violation_count
            and record.below_count
            + record.near_count
            + record.above_count
            == record.added_support
            and ContextualMechanismClassifier._state_violation_count(
                edge.removed_property_value,
                record,
            )
            == record.added_violation_count
        )

    @staticmethod
    def _intersection_reconciles(
        pair: tuple[RelaxationAccountingRecord, ...],
    ) -> bool:
        left, right = pair
        if (
            left.witness_overlap_count != right.witness_overlap_count
            or left.witness_intersection_identity_sha256
            != right.witness_intersection_identity_sha256
        ):
            return False
        overlap = left.witness_overlap_count
        if overlap > min(
            left.violation_witness_identity_count,
            right.violation_witness_identity_count,
        ):
            return False
        return (
            left.witness_intersection_identity_sha256 == _EMPTY_IDENTITY
        ) == (overlap == 0)

    @staticmethod
    def _state_violation_count(
        removed_value: str,
        record: RelaxationAccountingRecord,
    ) -> int:
        if removed_value == "below":
            return record.near_count + record.above_count
        if removed_value == "near":
            return record.below_count + record.above_count
        if removed_value == "above":
            return record.below_count + record.near_count
        return -1

    @classmethod
    def _all_witnesses_are_boundaries(
        cls,
        edge: ContextualStudyEdge,
        records: tuple[RelaxationAccountingRecord, ...],
    ) -> bool:
        boundary_counts = {
            "below": lambda record: record.exact_positive_half_count,
            "near": lambda record: record.exact_negative_half_count,
            "above": lambda record: (
                record.exact_negative_half_count
                + record.exact_positive_half_count
            ),
        }
        counter = boundary_counts.get(edge.removed_property_value)
        return counter is not None and all(
            counter(record) == record.added_violation_count
            for record in records
        )

    @staticmethod
    def _one_adjacent_state(
        edge: ContextualStudyEdge,
        records: tuple[RelaxationAccountingRecord, ...],
        totals: dict[int, int],
    ) -> bool:
        if not (totals[0] > 0 and totals[1] > 0):
            return False
        if edge.removed_property_value in ("below", "above"):
            return all(
                record.added_violation_count == record.near_count
                for record in records
            )
        if edge.removed_property_value == "near":
            below = sum(record.below_count for record in records)
            above = sum(record.above_count for record in records)
            return (below > 0) != (above > 0)
        return False

    def _result(
        self,
        *,
        edge: ContextualStudyEdge,
        observed: int,
        mechanism: str,
        reason: str | None,
    ) -> EdgeMechanismClassification:
        return EdgeMechanismClassification(
            edge_identity_hash=edge.edge_identity_hash,
            mechanism=mechanism,
            expected_record_count=(
                len(self._configuration.expected_years) * 2
            ),
            observed_record_count=observed,
            mechanism_identified=mechanism != "Unresolved",
            reason=reason,
        )
