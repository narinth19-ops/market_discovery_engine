from __future__ import annotations

from collections.abc import Iterable

from src.research.analysis.candidate_mask_equivalence_domain import (
    CandidateMaskEquivalenceEdge,
    CandidateMaskEquivalenceGroup,
    CandidateMaskEquivalenceRelationship,
    CandidateScientificUniverseIdentity,
)
from src.research.candidate.canonical import canonical_candidate_name
from src.research.candidate.parser import CandidateParser
from src.research.provenance.canonical import compute_research_run_id


class CandidateMaskEquivalenceBuilder:
    """Build immutable groups from pre-verified equivalence evidence."""

    def __init__(self) -> None:
        self._parser = CandidateParser()

    def build(
        self,
        *,
        candidate_population: Iterable[str],
        scientific_universe: CandidateScientificUniverseIdentity,
        verified_edges: Iterable[CandidateMaskEquivalenceEdge],
        relationships: Iterable[CandidateMaskEquivalenceRelationship],
    ) -> tuple[CandidateMaskEquivalenceGroup, ...]:
        candidates = self._validate_population(candidate_population)
        universe_identity = scientific_universe.universe_identity_sha256
        edges = self._validate_edges(
            verified_edges=verified_edges,
            candidates=frozenset(candidates),
            universe_identity=universe_identity,
        )
        self._validate_relationships(
            relationships=relationships,
            edges=edges,
            candidates=frozenset(candidates),
        )

        adjacency = {candidate: set() for candidate in candidates}
        for edge in edges:
            adjacency[edge.candidate_a].add(edge.candidate_b)
            adjacency[edge.candidate_b].add(edge.candidate_a)

        groups: list[CandidateMaskEquivalenceGroup] = []
        unvisited = set(candidates)
        while unvisited:
            root = min(unvisited)
            stack = [root]
            component: set[str] = set()
            while stack:
                candidate = stack.pop()
                if candidate in component:
                    continue
                component.add(candidate)
                unvisited.discard(candidate)
                stack.extend(
                    sorted(
                        adjacency[candidate] - component,
                        reverse=True,
                    )
                )

            members = tuple(sorted(component))
            edge_identities = tuple(
                sorted(
                    edge.edge_identity_sha256
                    for edge in edges
                    if (
                        edge.candidate_a in component
                        and edge.candidate_b in component
                    )
                )
            )
            group_identity = compute_research_run_id(
                {
                    "contract_version": 1,
                    "scientific_universe_identity_sha256": (
                        universe_identity
                    ),
                    "member_candidates": list(members),
                    "relationship_edge_identities": list(
                        edge_identities
                    ),
                }
            )
            groups.append(
                CandidateMaskEquivalenceGroup(
                    group_identity_sha256=group_identity,
                    scientific_universe_identity_sha256=(
                        universe_identity
                    ),
                    member_candidates=members,
                    relationship_edge_identities=edge_identities,
                )
            )

        ordered_groups = tuple(
            sorted(groups, key=lambda group: group.member_candidates)
        )
        self._validate_partition(
            groups=ordered_groups,
            candidates=candidates,
        )
        return ordered_groups

    def _validate_population(
        self,
        candidate_population: Iterable[str],
    ) -> tuple[str, ...]:
        supplied = tuple(candidate_population)
        if not supplied:
            raise ValueError("candidate population must not be empty")

        canonical: list[str] = []
        for candidate in supplied:
            try:
                parsed = self._parser.parse(candidate)
            except (TypeError, ValueError) as error:
                raise ValueError(
                    f"invalid canonical candidate: {candidate!r}"
                ) from error
            normalized = canonical_candidate_name(parsed)
            if normalized != candidate:
                raise ValueError(
                    f"invalid canonical candidate: {candidate!r}"
                )
            canonical.append(normalized)

        if len(set(canonical)) != len(canonical):
            raise ValueError("duplicate candidate population entry")
        return tuple(sorted(canonical))

    def _validate_edges(
        self,
        *,
        verified_edges: Iterable[CandidateMaskEquivalenceEdge],
        candidates: frozenset[str],
        universe_identity: str,
    ) -> tuple[CandidateMaskEquivalenceEdge, ...]:
        edges = tuple(verified_edges)
        seen_pairs: set[tuple[str, str]] = set()
        seen_identities: set[str] = set()
        for edge in edges:
            if not isinstance(edge, CandidateMaskEquivalenceEdge):
                raise ValueError("verified edge has invalid type")
            if edge.evidence_complete is not True:
                raise ValueError(
                    "verified edge requires complete evidence"
                )
            if edge.scientific_universe_identity_sha256 != universe_identity:
                raise ValueError(
                    "verified edge belongs to a different "
                    "scientific universe"
                )
            pair = (edge.candidate_a, edge.candidate_b)
            if not set(pair) <= candidates:
                raise ValueError(
                    "verified edge endpoint is outside candidate population"
                )
            if pair in seen_pairs or edge.edge_identity_sha256 in seen_identities:
                raise ValueError("duplicate verified edge")
            seen_pairs.add(pair)
            seen_identities.add(edge.edge_identity_sha256)
        return tuple(
            sorted(edges, key=lambda edge: edge.edge_identity_sha256)
        )

    def _validate_relationships(
        self,
        *,
        relationships: Iterable[CandidateMaskEquivalenceRelationship],
        edges: tuple[CandidateMaskEquivalenceEdge, ...],
        candidates: frozenset[str],
    ) -> None:
        edges_by_identity = {
            edge.edge_identity_sha256: edge for edge in edges
        }
        seen_relationships: set[str] = set()
        seen_edges: set[str] = set()
        for relationship in relationships:
            if not isinstance(
                relationship,
                CandidateMaskEquivalenceRelationship,
            ):
                raise ValueError("relationship has invalid type")
            if relationship.relationship_identity_sha256 in seen_relationships:
                raise ValueError("duplicate relationship identity")
            if relationship.edge_identity_sha256 in seen_edges:
                raise ValueError("duplicate relationship for verified edge")
            if not {
                relationship.candidate_a,
                relationship.candidate_b,
            } <= candidates:
                raise ValueError(
                    "relationship endpoint is outside candidate population"
                )
            edge = edges_by_identity.get(relationship.edge_identity_sha256)
            if edge is None:
                raise ValueError("orphan relationship")
            if (
                relationship.candidate_a,
                relationship.candidate_b,
            ) != (edge.candidate_a, edge.candidate_b):
                raise ValueError(
                    "relationship endpoints do not match verified edge"
                )
            seen_relationships.add(
                relationship.relationship_identity_sha256
            )
            seen_edges.add(relationship.edge_identity_sha256)

    def _validate_partition(
        self,
        *,
        groups: tuple[CandidateMaskEquivalenceGroup, ...],
        candidates: tuple[str, ...],
    ) -> None:
        members = tuple(
            candidate
            for group in groups
            for candidate in group.member_candidates
        )
        if len(members) != len(set(members)):
            raise ValueError("candidate assigned to multiple groups")
        if tuple(sorted(members)) != candidates:
            raise ValueError("incomplete candidate population coverage")
