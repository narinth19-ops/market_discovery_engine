from __future__ import annotations

from collections.abc import Iterable
from dataclasses import replace

from src.research.analysis.candidate_mask_equivalence_domain import (
    CandidateMaskEquivalenceEdge,
    CandidateMaskEquivalenceGroup,
    CandidateMaskEquivalenceReconciliation,
    CandidateMaskEquivalenceRelationship,
    CandidateRepresentativeAssignment,
    CandidateScientificUniverseIdentity,
)
from src.research.candidate.canonical import canonical_candidate_name
from src.research.candidate.parser import CandidateParser
from src.research.provenance.canonical import compute_research_run_id


SELECTION_RULE = "fewest_predicates_then_lexicographic"


class CandidateMaskEquivalenceReconciler:
    """Validate a completed immutable mask-equivalence package."""

    def __init__(self) -> None:
        self._parser = CandidateParser()

    def reconcile(
        self,
        *,
        candidate_population: Iterable[str],
        scientific_universe: CandidateScientificUniverseIdentity,
        groups: Iterable[CandidateMaskEquivalenceGroup],
        representative_assignments: Iterable[
            CandidateRepresentativeAssignment
        ],
        verified_edges: Iterable[CandidateMaskEquivalenceEdge],
        relationships: Iterable[CandidateMaskEquivalenceRelationship],
    ) -> CandidateMaskEquivalenceReconciliation:
        candidates = self._validate_population(candidate_population)
        universe_identity = scientific_universe.universe_identity_sha256
        ordered_groups, candidate_groups = self._validate_groups(
            groups=groups,
            candidates=candidates,
            universe_identity=universe_identity,
        )
        ordered_assignments = self._validate_assignments(
            assignments=representative_assignments,
            groups=ordered_groups,
        )
        ordered_edges = self._validate_edges(
            edges=verified_edges,
            groups=ordered_groups,
            candidate_groups=candidate_groups,
            universe_identity=universe_identity,
        )
        ordered_relationships = self._validate_relationships(
            relationships=relationships,
            edges=ordered_edges,
            candidate_groups=candidate_groups,
        )

        reconciliation_identity = compute_research_run_id(
            {
                "contract_version": 1,
                "scientific_universe_identity_sha256": (
                    universe_identity
                ),
                "candidate_population": list(candidates),
                "group_identities": [
                    group.group_identity_sha256
                    for group in ordered_groups
                ],
                "assignment_identities": [
                    assignment.assignment_identity_sha256
                    for assignment in ordered_assignments
                ],
                "verified_edge_identities": [
                    edge.edge_identity_sha256
                    for edge in ordered_edges
                ],
                "relationship_identities": [
                    relationship.relationship_identity_sha256
                    for relationship in ordered_relationships
                ],
            }
        )
        member_count = sum(
            len(group.member_candidates) for group in ordered_groups
        )
        return CandidateMaskEquivalenceReconciliation(
            reconciliation_identity_sha256=reconciliation_identity,
            scientific_universe_identity_sha256=universe_identity,
            expected_candidate_count=len(candidates),
            observed_candidate_count=len(candidate_groups),
            expected_member_count=len(candidates),
            observed_member_count=member_count,
            group_count=len(ordered_groups),
            representative_count=len(ordered_assignments),
            orphan_representative_assignment_count=0,
            verified_edge_count=len(ordered_edges),
            grouped_edge_count=len(ordered_edges),
            orphan_edge_count=0,
            relationship_count=len(ordered_relationships),
            covered_relationship_count=len(ordered_relationships),
            duplicate_member_count=0,
            missing_member_count=0,
            overlapping_member_count=0,
            orphan_relationship_count=0,
            irreversible_mapping_count=0,
            reconciled=True,
        )

    def _validate_population(
        self,
        candidate_population: Iterable[str],
    ) -> tuple[str, ...]:
        supplied = tuple(candidate_population)
        if not supplied:
            raise ValueError("candidate population must not be empty")
        canonical = tuple(
            self._canonical_candidate(candidate) for candidate in supplied
        )
        if len(set(canonical)) != len(canonical):
            raise ValueError("duplicate candidate population entry")
        return tuple(sorted(canonical))

    def _validate_groups(
        self,
        *,
        groups: Iterable[CandidateMaskEquivalenceGroup],
        candidates: tuple[str, ...],
        universe_identity: str,
    ) -> tuple[
        tuple[CandidateMaskEquivalenceGroup, ...],
        dict[str, str],
    ]:
        supplied = tuple(groups)
        if not supplied:
            raise ValueError("equivalence groups must not be empty")
        seen_group_identities: set[str] = set()
        candidate_groups: dict[str, str] = {}
        population = frozenset(candidates)

        for group in supplied:
            if not isinstance(group, CandidateMaskEquivalenceGroup):
                raise ValueError("equivalence group has invalid type")
            replace(group)
            if group.group_identity_sha256 in seen_group_identities:
                raise ValueError("duplicate group identity")
            if (
                group.scientific_universe_identity_sha256
                != universe_identity
            ):
                raise ValueError(
                    "group belongs to a different scientific universe"
                )
            expected_identity = compute_research_run_id(
                {
                    "contract_version": group.contract_version,
                    "scientific_universe_identity_sha256": (
                        universe_identity
                    ),
                    "member_candidates": list(group.member_candidates),
                    "relationship_edge_identities": list(
                        group.relationship_edge_identities
                    ),
                }
            )
            if group.group_identity_sha256 != expected_identity:
                raise ValueError("deterministic group identity mismatch")
            seen_group_identities.add(group.group_identity_sha256)

            for candidate in group.member_candidates:
                self._canonical_candidate(candidate)
                if candidate not in population:
                    raise ValueError(
                        "group member is outside candidate population"
                    )
                if candidate in candidate_groups:
                    raise ValueError("overlapping groups")
                candidate_groups[candidate] = group.group_identity_sha256

        if frozenset(candidate_groups) != population:
            raise ValueError("incomplete population coverage")
        return (
            tuple(
                sorted(
                    supplied,
                    key=lambda group: group.group_identity_sha256,
                )
            ),
            candidate_groups,
        )

    def _validate_assignments(
        self,
        *,
        assignments: Iterable[CandidateRepresentativeAssignment],
        groups: tuple[CandidateMaskEquivalenceGroup, ...],
    ) -> tuple[CandidateRepresentativeAssignment, ...]:
        groups_by_identity = {
            group.group_identity_sha256: group for group in groups
        }
        seen_assignment_identities: set[str] = set()
        seen_group_identities: set[str] = set()
        supplied = tuple(assignments)

        for assignment in supplied:
            if not isinstance(
                assignment,
                CandidateRepresentativeAssignment,
            ):
                raise ValueError(
                    "representative assignment has invalid type"
                )
            replace(assignment)
            if (
                assignment.assignment_identity_sha256
                in seen_assignment_identities
                or assignment.group_identity_sha256
                in seen_group_identities
            ):
                raise ValueError("duplicate representative assignment")
            group = groups_by_identity.get(
                assignment.group_identity_sha256
            )
            if group is None:
                raise ValueError("orphan representative assignment")
            if assignment.member_candidates != group.member_candidates:
                raise ValueError(
                    "representative assignment members do not match group"
                )

            predicate_count = len(
                self._parser.parse(
                    assignment.representative_candidate
                )
            )
            expected_representative_identity = compute_research_run_id(
                {
                    "contract_version": 1,
                    "group_identity_sha256": group.group_identity_sha256,
                    "representative_candidate": (
                        assignment.representative_candidate
                    ),
                    "predicate_count": predicate_count,
                    "selection_rule": SELECTION_RULE,
                }
            )
            if (
                assignment.representative_identity_sha256
                != expected_representative_identity
            ):
                raise ValueError(
                    "deterministic representative identity mismatch"
                )
            expected_assignment_identity = compute_research_run_id(
                {
                    "contract_version": 1,
                    "group_identity_sha256": group.group_identity_sha256,
                    "representative_identity_sha256": (
                        expected_representative_identity
                    ),
                    "representative_candidate": (
                        assignment.representative_candidate
                    ),
                    "member_candidates": list(
                        assignment.member_candidates
                    ),
                    "selection_rule": assignment.selection_rule,
                    "tie_break_reason": assignment.tie_break_reason,
                }
            )
            if (
                assignment.assignment_identity_sha256
                != expected_assignment_identity
            ):
                raise ValueError(
                    "deterministic assignment identity mismatch"
                )
            seen_assignment_identities.add(
                assignment.assignment_identity_sha256
            )
            seen_group_identities.add(assignment.group_identity_sha256)

        if seen_group_identities != frozenset(groups_by_identity):
            raise ValueError("incomplete representative coverage")
        return tuple(
            sorted(
                supplied,
                key=lambda assignment: (
                    assignment.assignment_identity_sha256
                ),
            )
        )

    def _validate_edges(
        self,
        *,
        edges: Iterable[CandidateMaskEquivalenceEdge],
        groups: tuple[CandidateMaskEquivalenceGroup, ...],
        candidate_groups: dict[str, str],
        universe_identity: str,
    ) -> tuple[CandidateMaskEquivalenceEdge, ...]:
        supplied = tuple(edges)
        seen_edge_identities: set[str] = set()
        referenced_edges: dict[str, str] = {}
        for group in groups:
            for edge_identity in group.relationship_edge_identities:
                if edge_identity in referenced_edges:
                    raise ValueError(
                        "verified edge is referenced by multiple groups"
                    )
                referenced_edges[edge_identity] = (
                    group.group_identity_sha256
                )

        for edge in supplied:
            if not isinstance(edge, CandidateMaskEquivalenceEdge):
                raise ValueError("verified edge has invalid type")
            replace(edge)
            if edge.edge_identity_sha256 in seen_edge_identities:
                raise ValueError("duplicate verified edge identity")
            if edge.scientific_universe_identity_sha256 != universe_identity:
                raise ValueError(
                    "verified edge belongs to a different "
                    "scientific universe"
                )
            endpoint_groups = {
                candidate_groups.get(edge.candidate_a),
                candidate_groups.get(edge.candidate_b),
            }
            if None in endpoint_groups or len(endpoint_groups) != 1:
                raise ValueError("orphan verified edge")
            group_identity = next(iter(endpoint_groups))
            if referenced_edges.get(edge.edge_identity_sha256) != group_identity:
                raise ValueError("orphan verified edge")
            seen_edge_identities.add(edge.edge_identity_sha256)

        if seen_edge_identities != frozenset(referenced_edges):
            raise ValueError("orphan verified edge")
        return tuple(
            sorted(
                supplied,
                key=lambda edge: edge.edge_identity_sha256,
            )
        )

    def _validate_relationships(
        self,
        *,
        relationships: Iterable[CandidateMaskEquivalenceRelationship],
        edges: tuple[CandidateMaskEquivalenceEdge, ...],
        candidate_groups: dict[str, str],
    ) -> tuple[CandidateMaskEquivalenceRelationship, ...]:
        supplied = tuple(relationships)
        edges_by_identity = {
            edge.edge_identity_sha256: edge for edge in edges
        }
        seen_relationship_identities: set[str] = set()
        for relationship in supplied:
            if not isinstance(
                relationship,
                CandidateMaskEquivalenceRelationship,
            ):
                raise ValueError("relationship has invalid type")
            replace(relationship)
            if (
                relationship.relationship_identity_sha256
                in seen_relationship_identities
            ):
                raise ValueError("duplicate relationship identity")
            edge = edges_by_identity.get(
                relationship.edge_identity_sha256
            )
            if edge is None:
                raise ValueError("orphan relationship")
            endpoint_groups = {
                candidate_groups.get(relationship.candidate_a),
                candidate_groups.get(relationship.candidate_b),
            }
            if None in endpoint_groups or len(endpoint_groups) != 1:
                raise ValueError("cross-group relationship")
            if (
                relationship.candidate_a,
                relationship.candidate_b,
            ) != (edge.candidate_a, edge.candidate_b):
                raise ValueError(
                    "relationship endpoints do not match verified edge"
                )
            seen_relationship_identities.add(
                relationship.relationship_identity_sha256
            )
        return tuple(
            sorted(
                supplied,
                key=lambda relationship: (
                    relationship.relationship_identity_sha256
                ),
            )
        )

    def _canonical_candidate(self, candidate: str) -> str:
        try:
            parsed = self._parser.parse(candidate)
        except (TypeError, ValueError) as error:
            raise ValueError(
                f"invalid canonical candidate: {candidate!r}"
            ) from error
        if canonical_candidate_name(parsed) != candidate:
            raise ValueError(
                f"invalid canonical candidate: {candidate!r}"
            )
        return candidate
