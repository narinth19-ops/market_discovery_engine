from __future__ import annotations

from dataclasses import dataclass
from typing import Literal


RelationshipExplanation = Literal[
    "Formal implication",
    "Contextual non-binding",
    "Empirical implication",
]
RELATIONSHIP_EXPLANATIONS: tuple[
    RelationshipExplanation,
    ...,
] = (
    "Formal implication",
    "Contextual non-binding",
    "Empirical implication",
)
ImplicationDirection = Literal[
    "candidate_a_to_candidate_b",
    "candidate_b_to_candidate_a",
    "not_applicable",
]
RepresentativeSelectionRule = Literal[
    "fewest_predicates_then_lexicographic",
]
RepresentativeTieBreakReason = Literal[
    "singleton",
    "fewest_predicates",
    "lexicographic_tie_break",
]


def _require_nonempty(value: str, field_name: str) -> None:
    if not isinstance(value, str) or not value:
        raise ValueError(f"{field_name} must not be empty")


def _require_sha256(value: str, field_name: str) -> None:
    _require_nonempty(value, field_name)
    digest = value.removeprefix("sha256:")
    if (
        not value.startswith("sha256:")
        or len(digest) != 64
        or any(
            character not in "0123456789abcdef"
            for character in digest
        )
    ):
        raise ValueError(
            f"{field_name} must use sha256:<64 lowercase hex>"
        )


def _require_nonnegative(value: int, field_name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(
            f"{field_name} must be a non-negative integer"
        )


def _require_positive(value: int, field_name: str) -> None:
    _require_nonnegative(value, field_name)
    if value == 0:
        raise ValueError(f"{field_name} must be positive")


def _require_ordered_unique_strings(
    values: tuple[str, ...],
    field_name: str,
    *,
    allow_empty: bool = False,
) -> None:
    if (
        (not values and not allow_empty)
        or tuple(sorted(values)) != values
        or len(set(values)) != len(values)
        or any(
            not isinstance(value, str) or not value
            for value in values
        )
    ):
        raise ValueError(
            f"{field_name} must contain unique non-empty "
            "strings in canonical order"
        )


@dataclass(frozen=True, order=True)
class CandidateScientificUniverseIdentity:
    universe_identity_sha256: str
    observation_partitions: tuple[tuple[int, str], ...]
    boundary_identity_sha256: str
    feature_contract_identity_sha256: str
    candidate_contract_identity_sha256: str
    source_run_ids: tuple[str, ...]
    contract_version: int = 1

    def __post_init__(self) -> None:
        for field_name in (
            "universe_identity_sha256",
            "boundary_identity_sha256",
            "feature_contract_identity_sha256",
            "candidate_contract_identity_sha256",
        ):
            _require_sha256(getattr(self, field_name), field_name)
        _require_positive(self.contract_version, "contract_version")
        years = tuple(
            year for year, _ in self.observation_partitions
        )
        if (
            not years
            or years != tuple(sorted(years))
            or len(set(years)) != len(years)
        ):
            raise ValueError(
                "observation_partitions must contain unique "
                "years in chronological order"
            )
        for year, identity in self.observation_partitions:
            _require_positive(year, "observation partition year")
            _require_sha256(
                identity,
                "observation partition identity",
            )
        _require_ordered_unique_strings(
            self.source_run_ids,
            "source_run_ids",
        )
        for run_id in self.source_run_ids:
            _require_sha256(run_id, "source run identity")


@dataclass(frozen=True, order=True)
class CandidateMaskEquivalenceEdge:
    edge_identity_sha256: str
    candidate_a: str
    candidate_b: str
    scientific_universe_identity_sha256: str
    annual_mask_identities: tuple[tuple[int, str], ...]
    evidence_run_id: str
    evidence_complete: bool
    contract_version: int = 1

    def __post_init__(self) -> None:
        for field_name in (
            "edge_identity_sha256",
            "scientific_universe_identity_sha256",
            "evidence_run_id",
        ):
            _require_sha256(getattr(self, field_name), field_name)
        for field_name in ("candidate_a", "candidate_b"):
            _require_nonempty(getattr(self, field_name), field_name)
        if self.candidate_a >= self.candidate_b:
            raise ValueError(
                "edge candidates must be distinct and in "
                "canonical order"
            )
        years = tuple(year for year, _ in self.annual_mask_identities)
        if (
            not years
            or years != tuple(sorted(years))
            or len(set(years)) != len(years)
        ):
            raise ValueError(
                "annual_mask_identities must contain unique "
                "years in chronological order"
            )
        for year, identity in self.annual_mask_identities:
            _require_positive(year, "annual mask year")
            _require_sha256(identity, "annual mask identity")
        if self.evidence_complete is not True:
            raise ValueError(
                "mask-equivalence edge requires complete evidence"
            )
        _require_positive(self.contract_version, "contract_version")


@dataclass(frozen=True, order=True)
class CandidateMaskEquivalenceGroup:
    group_identity_sha256: str
    scientific_universe_identity_sha256: str
    member_candidates: tuple[str, ...]
    relationship_edge_identities: tuple[str, ...]
    contract_version: int = 1

    def __post_init__(self) -> None:
        _require_sha256(
            self.group_identity_sha256,
            "group_identity_sha256",
        )
        _require_sha256(
            self.scientific_universe_identity_sha256,
            "scientific_universe_identity_sha256",
        )
        _require_ordered_unique_strings(
            self.member_candidates,
            "member_candidates",
        )
        _require_ordered_unique_strings(
            self.relationship_edge_identities,
            "relationship_edge_identities",
            allow_empty=True,
        )
        for identity in self.relationship_edge_identities:
            _require_sha256(identity, "relationship edge identity")
        if (
            len(self.member_candidates) > 1
            and not self.relationship_edge_identities
        ):
            raise ValueError(
                "multi-member group requires relationship evidence"
            )
        if (
            len(self.member_candidates) == 1
            and self.relationship_edge_identities
        ):
            raise ValueError(
                "singleton group cannot have relationship evidence"
            )
        _require_positive(self.contract_version, "contract_version")


@dataclass(frozen=True, order=True)
class CandidateMaskEquivalenceMember:
    group_identity_sha256: str
    candidate: str
    member_ordinal: int

    def __post_init__(self) -> None:
        _require_sha256(
            self.group_identity_sha256,
            "group_identity_sha256",
        )
        _require_nonempty(self.candidate, "candidate")
        _require_nonnegative(self.member_ordinal, "member_ordinal")


@dataclass(frozen=True, order=True)
class CandidateRepresentative:
    representative_identity_sha256: str
    group_identity_sha256: str
    candidate: str
    predicate_count: int
    member_count: int
    selection_rule: RepresentativeSelectionRule

    def __post_init__(self) -> None:
        _require_sha256(
            self.representative_identity_sha256,
            "representative_identity_sha256",
        )
        _require_sha256(
            self.group_identity_sha256,
            "group_identity_sha256",
        )
        _require_nonempty(self.candidate, "candidate")
        _require_positive(self.predicate_count, "predicate_count")
        _require_positive(self.member_count, "member_count")
        if (
            self.selection_rule
            != "fewest_predicates_then_lexicographic"
        ):
            raise ValueError("invalid representative selection rule")


@dataclass(frozen=True, order=True)
class CandidateRepresentativeAssignment:
    assignment_identity_sha256: str
    group_identity_sha256: str
    representative_identity_sha256: str
    representative_candidate: str
    member_candidates: tuple[str, ...]
    selection_rule: RepresentativeSelectionRule
    tie_break_reason: RepresentativeTieBreakReason

    def __post_init__(self) -> None:
        for field_name in (
            "assignment_identity_sha256",
            "group_identity_sha256",
            "representative_identity_sha256",
        ):
            _require_sha256(getattr(self, field_name), field_name)
        _require_nonempty(
            self.representative_candidate,
            "representative_candidate",
        )
        _require_ordered_unique_strings(
            self.member_candidates,
            "member_candidates",
        )
        if self.representative_candidate not in self.member_candidates:
            raise ValueError(
                "representative candidate must be an assigned member"
            )
        if (
            self.selection_rule
            != "fewest_predicates_then_lexicographic"
        ):
            raise ValueError("invalid representative selection rule")
        if self.tie_break_reason not in (
            "singleton",
            "fewest_predicates",
            "lexicographic_tie_break",
        ):
            raise ValueError("invalid representative tie-break reason")
        if (
            len(self.member_candidates) == 1
        ) != (self.tie_break_reason == "singleton"):
            raise ValueError(
                "singleton tie-break reason must match group size"
            )


@dataclass(frozen=True, order=True)
class CandidateMaskEquivalenceRelationship:
    relationship_identity_sha256: str
    edge_identity_sha256: str
    candidate_a: str
    candidate_b: str
    explanation: RelationshipExplanation
    implication_direction: ImplicationDirection
    evidence_run_ids: tuple[str, ...]

    def __post_init__(self) -> None:
        for field_name in (
            "relationship_identity_sha256",
            "edge_identity_sha256",
        ):
            _require_sha256(getattr(self, field_name), field_name)
        for field_name in ("candidate_a", "candidate_b"):
            _require_nonempty(getattr(self, field_name), field_name)
        if self.candidate_a >= self.candidate_b:
            raise ValueError(
                "relationship candidates must be distinct and "
                "in canonical order"
            )
        if self.explanation not in RELATIONSHIP_EXPLANATIONS:
            raise ValueError("invalid relationship explanation")
        if self.implication_direction not in (
            "candidate_a_to_candidate_b",
            "candidate_b_to_candidate_a",
            "not_applicable",
        ):
            raise ValueError("invalid implication direction")
        _require_ordered_unique_strings(
            self.evidence_run_ids,
            "evidence_run_ids",
        )
        for run_id in self.evidence_run_ids:
            _require_sha256(run_id, "evidence run identity")


@dataclass(frozen=True, order=True)
class CandidateMaskEquivalenceSummary:
    scientific_universe_identity_sha256: str
    candidate_count: int
    group_count: int
    singleton_group_count: int
    multi_member_group_count: int
    relationship_count: int
    representative_count: int

    def __post_init__(self) -> None:
        _require_sha256(
            self.scientific_universe_identity_sha256,
            "scientific_universe_identity_sha256",
        )
        for field_name in (
            "candidate_count",
            "group_count",
            "singleton_group_count",
            "multi_member_group_count",
            "relationship_count",
            "representative_count",
        ):
            _require_nonnegative(getattr(self, field_name), field_name)
        if (
            self.singleton_group_count
            + self.multi_member_group_count
            != self.group_count
            or self.representative_count != self.group_count
            or self.group_count > self.candidate_count
        ):
            raise ValueError(
                "equivalence summary totals do not reconcile"
            )


@dataclass(frozen=True, order=True)
class CandidateMaskEquivalenceReconciliation:
    reconciliation_identity_sha256: str
    scientific_universe_identity_sha256: str
    expected_candidate_count: int
    observed_candidate_count: int
    expected_member_count: int
    observed_member_count: int
    group_count: int
    representative_count: int
    orphan_representative_assignment_count: int
    verified_edge_count: int
    grouped_edge_count: int
    orphan_edge_count: int
    relationship_count: int
    covered_relationship_count: int
    duplicate_member_count: int
    missing_member_count: int
    overlapping_member_count: int
    orphan_relationship_count: int
    irreversible_mapping_count: int
    reconciled: bool

    def __post_init__(self) -> None:
        for field_name in (
            "reconciliation_identity_sha256",
            "scientific_universe_identity_sha256",
        ):
            _require_sha256(getattr(self, field_name), field_name)
        for field_name in (
            "expected_candidate_count",
            "observed_candidate_count",
            "expected_member_count",
            "observed_member_count",
            "group_count",
            "representative_count",
            "orphan_representative_assignment_count",
            "verified_edge_count",
            "grouped_edge_count",
            "orphan_edge_count",
            "relationship_count",
            "covered_relationship_count",
            "duplicate_member_count",
            "missing_member_count",
            "overlapping_member_count",
            "orphan_relationship_count",
            "irreversible_mapping_count",
        ):
            _require_nonnegative(getattr(self, field_name), field_name)
        if not isinstance(self.reconciled, bool):
            raise ValueError("reconciled must be boolean")
        if self.reconciled and (
            self.expected_candidate_count
            != self.observed_candidate_count
            or self.expected_member_count
            != self.observed_member_count
            or self.expected_candidate_count
            != self.expected_member_count
            or self.group_count != self.representative_count
            or self.orphan_representative_assignment_count != 0
            or self.verified_edge_count != self.grouped_edge_count
            or self.orphan_edge_count != 0
            or self.relationship_count
            != self.covered_relationship_count
            or self.duplicate_member_count != 0
            or self.missing_member_count != 0
            or self.overlapping_member_count != 0
            or self.orphan_relationship_count != 0
            or self.irreversible_mapping_count != 0
        ):
            raise ValueError(
                "reconciled equivalence state requires complete, "
                "unique, reversible mappings"
            )
