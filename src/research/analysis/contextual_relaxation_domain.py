from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Literal


EvidenceStatus = Literal["Complete", "Invalid"]
Mechanism = Literal[
    "Unresolved",
    "Data-support absence",
    "Contextual non-binding",
    "Boundary exclusion",
    "Support restriction",
    "Feature-geometry interaction",
    "Context interaction",
    "Mixed mechanism",
]
MECHANISMS: tuple[Mechanism, ...] = (
    "Unresolved",
    "Data-support absence",
    "Contextual non-binding",
    "Boundary exclusion",
    "Support restriction",
    "Feature-geometry interaction",
    "Context interaction",
    "Mixed mechanism",
)


def _require_nonempty(value: str, field_name: str) -> None:
    if not isinstance(value, str) or not value:
        raise ValueError(f"{field_name} must not be empty")


def _require_sha256(value: str, field_name: str) -> None:
    _require_nonempty(value, field_name)
    prefix = "sha256:"
    digest = value.removeprefix(prefix)
    if (
        not value.startswith(prefix)
        or len(digest) != 64
        or any(character not in "0123456789abcdef" for character in digest)
    ):
        raise ValueError(
            f"{field_name} must use sha256:<64 lowercase hex>"
        )


def _require_nonnegative(value: int, field_name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(
            f"{field_name} must be a non-negative integer"
        )


@dataclass(frozen=True, order=True)
class ContextualStudyEdge:
    edge_ordinal: int
    child_candidate: str
    parent_candidate: str
    removed_property_name: str
    removed_property_value: str
    edge_identity_hash: str
    relaxation_predicates: tuple[str, ...]

    def __post_init__(self) -> None:
        _require_nonnegative(self.edge_ordinal, "edge_ordinal")
        for field_name in (
            "child_candidate",
            "parent_candidate",
            "removed_property_name",
            "removed_property_value",
        ):
            _require_nonempty(
                getattr(self, field_name),
                field_name,
            )
        _require_sha256(
            self.edge_identity_hash,
            "edge_identity_hash",
        )
        if (
            len(self.relaxation_predicates) != 2
            or len(set(self.relaxation_predicates)) != 2
            or tuple(sorted(self.relaxation_predicates))
            != self.relaxation_predicates
            or any(
                not isinstance(predicate, str) or not predicate
                for predicate in self.relaxation_predicates
            )
        ):
            raise ValueError(
                "relaxation_predicates must contain two "
                "distinct names in canonical order"
            )


@dataclass(frozen=True, order=True)
class FrozenBoundarySet:
    parent_candidate: str
    test_year: int
    q1_atr: float
    q2_atr: float
    q1_range_compression: float
    q2_range_compression: float
    q1_parkinson_volatility: float
    q2_parkinson_volatility: float
    boundary_identity: str

    def __post_init__(self) -> None:
        _require_nonempty(
            self.parent_candidate,
            "parent_candidate",
        )
        _require_nonnegative(self.test_year, "test_year")
        _require_sha256(
            self.boundary_identity,
            "boundary_identity",
        )
        for lower, upper in (
            (self.q1_atr, self.q2_atr),
            (
                self.q1_range_compression,
                self.q2_range_compression,
            ),
            (
                self.q1_parkinson_volatility,
                self.q2_parkinson_volatility,
            ),
        ):
            if (
                not isfinite(lower)
                or not isfinite(upper)
                or lower >= upper
            ):
                raise ValueError(
                    "frozen boundaries must be finite and "
                    "strictly increasing"
                )


@dataclass(frozen=True, order=True)
class PredicateRelaxation:
    edge_identity_hash: str
    parent_candidate: str
    predicate_name: str
    predicate_value: str
    relaxed_candidate: str
    relaxation_ordinal: int

    def __post_init__(self) -> None:
        _require_sha256(
            self.edge_identity_hash,
            "edge_identity_hash",
        )
        for field_name in (
            "parent_candidate",
            "predicate_name",
            "predicate_value",
            "relaxed_candidate",
        ):
            _require_nonempty(
                getattr(self, field_name),
                field_name,
            )
        _require_nonnegative(
            self.relaxation_ordinal,
            "relaxation_ordinal",
        )


@dataclass(frozen=True, order=True)
class ObservationPartitionIdentity:
    test_year: int
    row_count: int
    sha256: str

    def __post_init__(self) -> None:
        _require_nonnegative(self.test_year, "test_year")
        _require_nonnegative(self.row_count, "row_count")
        _require_sha256(self.sha256, "sha256")


@dataclass(frozen=True)
class RelaxationAccountingRecord:
    edge_identity_hash: str
    test_year: int
    relaxation_ordinal: int
    predicate_name: str
    predicate_value: str
    partition_identity: ObservationPartitionIdentity
    boundary_identity: str
    parent_mask_identity_sha256: str
    child_mask_identity_sha256: str
    relaxed_mask_identity_sha256: str
    violation_witness_identity_sha256: str
    violation_witness_identity_count: int
    witness_overlap_count: int
    witness_intersection_identity_sha256: str
    parent_support: int
    child_support: int
    relaxed_support: int
    added_support: int
    removed_support: int
    parent_satisfaction_count: int
    parent_violation_count: int
    relaxed_satisfaction_count: int
    relaxed_violation_count: int
    added_satisfaction_count: int
    added_violation_count: int
    support_delta: int
    support_delta_fraction: float
    exact_negative_half_count: int
    exact_positive_half_count: int
    below_count: int
    near_count: int
    above_count: int
    null_count: int
    unresolved_count: int
    warmup_count: int
    duplicate_count: int
    partition_duplicate_identity_count: int
    off_parent_support: int
    ordered_observation_identity_sha256: str
    evidence_status: EvidenceStatus
    failure_reason: str | None
    contract_version: int = 1

    def __post_init__(self) -> None:
        _require_sha256(
            self.edge_identity_hash,
            "edge_identity_hash",
        )
        _require_sha256(
            self.boundary_identity,
            "boundary_identity",
        )
        for field_name in (
            "parent_mask_identity_sha256",
            "child_mask_identity_sha256",
            "relaxed_mask_identity_sha256",
            "violation_witness_identity_sha256",
            "witness_intersection_identity_sha256",
        ):
            _require_sha256(
                getattr(self, field_name),
                field_name,
            )
        _require_sha256(
            self.ordered_observation_identity_sha256,
            "ordered_observation_identity_sha256",
        )
        _require_nonempty(self.predicate_name, "predicate_name")
        _require_nonempty(self.predicate_value, "predicate_value")
        for field_name in (
            "test_year",
            "relaxation_ordinal",
            "violation_witness_identity_count",
            "witness_overlap_count",
            "parent_support",
            "child_support",
            "relaxed_support",
            "added_support",
            "removed_support",
            "parent_satisfaction_count",
            "parent_violation_count",
            "relaxed_satisfaction_count",
            "relaxed_violation_count",
            "added_satisfaction_count",
            "added_violation_count",
            "exact_negative_half_count",
            "exact_positive_half_count",
            "below_count",
            "near_count",
            "above_count",
            "null_count",
            "unresolved_count",
            "warmup_count",
            "duplicate_count",
            "partition_duplicate_identity_count",
            "off_parent_support",
            "contract_version",
        ):
            _require_nonnegative(
                getattr(self, field_name),
                field_name,
            )
        if not isinstance(
            self.partition_identity,
            ObservationPartitionIdentity,
        ):
            raise ValueError(
                "partition_identity must be an "
                "ObservationPartitionIdentity"
            )
        if self.removed_support != 0:
            raise ValueError(
                "removed_support must be zero for "
                "monotone relaxation"
            )
        if (
            self.witness_overlap_count
            > self.violation_witness_identity_count
        ):
            raise ValueError(
                "witness_overlap_count cannot exceed "
                "violation_witness_identity_count"
            )
        if self.support_delta != (
            self.relaxed_support - self.parent_support
        ):
            raise ValueError(
                "support_delta must equal relaxed_support "
                "minus parent_support"
            )
        if (
            not isfinite(self.support_delta_fraction)
            or self.support_delta_fraction < 0.0
        ):
            raise ValueError(
                "support_delta_fraction must be finite "
                "and non-negative"
            )
        if self.evidence_status not in ("Complete", "Invalid"):
            raise ValueError("invalid evidence_status")
        if (
            self.evidence_status == "Complete"
            and self.failure_reason is not None
        ):
            raise ValueError(
                "complete evidence cannot have a failure_reason"
            )
        if (
            self.evidence_status == "Invalid"
            and not self.failure_reason
        ):
            raise ValueError(
                "invalid evidence requires a failure_reason"
            )


@dataclass(frozen=True, order=True)
class ViolationWitness:
    edge_identity_hash: str
    test_year: int
    relaxation_ordinal: int
    predicate_name: str
    observation_identity: str
    predicate_observed_value: str
    distance_state: str | None
    exact_boundary: bool

    def __post_init__(self) -> None:
        _require_sha256(
            self.edge_identity_hash,
            "edge_identity_hash",
        )
        _require_nonnegative(self.test_year, "test_year")
        _require_nonnegative(
            self.relaxation_ordinal,
            "relaxation_ordinal",
        )
        for field_name in (
            "predicate_name",
            "observation_identity",
            "predicate_observed_value",
        ):
            _require_nonempty(
                getattr(self, field_name),
                field_name,
            )
        if (
            self.distance_state is not None
            and self.distance_state
            not in ("below", "near", "above")
        ):
            raise ValueError("invalid distance_state")
        if not isinstance(self.exact_boundary, bool):
            raise ValueError("exact_boundary must be boolean")


@dataclass(frozen=True, order=True)
class EdgeMechanismClassification:
    edge_identity_hash: str
    mechanism: Mechanism
    expected_record_count: int
    observed_record_count: int
    mechanism_identified: bool
    reason: str | None

    def __post_init__(self) -> None:
        _require_sha256(
            self.edge_identity_hash,
            "edge_identity_hash",
        )
        if self.mechanism not in MECHANISMS:
            raise ValueError("invalid mechanism")
        _require_nonnegative(
            self.expected_record_count,
            "expected_record_count",
        )
        _require_nonnegative(
            self.observed_record_count,
            "observed_record_count",
        )
        if not isinstance(self.mechanism_identified, bool):
            raise ValueError(
                "mechanism_identified must be boolean"
            )
        if self.mechanism == "Unresolved":
            if self.mechanism_identified:
                raise ValueError(
                    "Unresolved mechanism cannot be identified"
                )
            if not self.reason:
                raise ValueError(
                    "Unresolved mechanism requires a reason"
                )
        elif not self.mechanism_identified:
            raise ValueError(
                "resolved mechanism must be identified"
            )


@dataclass(frozen=True)
class StudyReconciliation:
    expected_edge_count: int
    observed_edge_count: int
    expected_record_count: int
    observed_record_count: int
    classified_edge_count: int
    unresolved_edge_count: int
    duplicate_record_count: int
    missing_record_count: int
    silent_loss_count: int
    reconciled: bool

    def __post_init__(self) -> None:
        for field_name in (
            "expected_edge_count",
            "observed_edge_count",
            "expected_record_count",
            "observed_record_count",
            "classified_edge_count",
            "unresolved_edge_count",
            "duplicate_record_count",
            "missing_record_count",
            "silent_loss_count",
        ):
            _require_nonnegative(
                getattr(self, field_name),
                field_name,
            )
        if not isinstance(self.reconciled, bool):
            raise ValueError("reconciled must be boolean")
        if self.reconciled and (
            self.expected_edge_count != self.observed_edge_count
            or self.expected_record_count
            != self.observed_record_count
            or self.classified_edge_count
            + self.unresolved_edge_count
            != self.observed_edge_count
            or self.duplicate_record_count != 0
            or self.missing_record_count != 0
            or self.silent_loss_count != 0
        ):
            raise ValueError(
                "reconciled state requires complete, unique "
                "accounting without silent loss"
            )
