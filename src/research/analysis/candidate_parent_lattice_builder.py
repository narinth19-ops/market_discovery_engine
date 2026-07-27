from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Mapping
from dataclasses import dataclass

from src.research.candidate.canonical import (
    canonical_candidate_name,
)
from src.research.candidate.parser import CandidateParser


@dataclass(frozen=True)
class CandidateParentEdge:
    child_candidate: str
    child_depth: int
    removed_property_name: str
    removed_property_value: str
    parent_candidate: str
    parent_depth: int


@dataclass(frozen=True)
class ParentEvidenceCandidate:
    parent_candidate: str
    parent_depth: int
    source_edge_count: int
    parent_ordinal: int


@dataclass(frozen=True)
class CandidateParentLattice:
    edges: tuple[CandidateParentEdge, ...]
    parents: tuple[ParentEvidenceCandidate, ...]
    child_count: int
    edge_count: int
    unique_parent_count: int
    method_version: int = 1


class CandidateParentLatticeBuilder:
    def __init__(
        self,
        *,
        base_filters: Mapping[str, str],
        expected_child_depth: int,
    ) -> None:
        if not base_filters:
            raise ValueError(
                "base_filters must not be empty"
            )
        if not all(
            isinstance(name, str)
            and isinstance(value, str)
            for name, value in base_filters.items()
        ):
            raise ValueError(
                "base_filters must use JSON-compatible "
                "string values"
            )
        if expected_child_depth < 1:
            raise ValueError(
                "expected_child_depth must be positive"
            )

        self._base_filters = dict(base_filters)
        self._expected_child_depth = (
            expected_child_depth
        )
        self._parser = CandidateParser()

    def build(
        self,
        candidates: Iterable[str],
    ) -> CandidateParentLattice:
        canonical_children: list[
            tuple[str, dict[str, str]]
        ] = []
        seen_children: set[str] = set()

        for candidate in candidates:
            components = self._parse(candidate)
            canonical = canonical_candidate_name(
                components
            )
            if canonical in seen_children:
                raise ValueError(
                    "Duplicate canonical child candidate: "
                    f"{canonical!r}"
                )
            seen_children.add(canonical)
            self._validate_child(
                candidate=canonical,
                components=components,
            )
            canonical_children.append(
                (canonical, components)
            )

        edges: list[CandidateParentEdge] = []
        for child, components in sorted(
            canonical_children
        ):
            removable_names = sorted(
                set(components)
                - set(self._base_filters)
            )
            for removed_name in removable_names:
                parent_components = dict(components)
                removed_value = parent_components.pop(
                    removed_name
                )
                parent = canonical_candidate_name(
                    parent_components
                )
                if self._parse(parent) != parent_components:
                    raise ValueError(
                        "Parent candidate does not round-trip: "
                        f"{parent!r}"
                    )
                edges.append(
                    CandidateParentEdge(
                        child_candidate=child,
                        child_depth=(
                            self._expected_child_depth
                        ),
                        removed_property_name=removed_name,
                        removed_property_value=removed_value,
                        parent_candidate=parent,
                        parent_depth=(
                            self._expected_child_depth - 1
                        ),
                    )
                )

        ordered_edges = tuple(
            sorted(
                edges,
                key=lambda edge: (
                    edge.child_candidate,
                    edge.removed_property_name,
                    edge.parent_candidate,
                ),
            )
        )
        parent_counts = Counter(
            edge.parent_candidate
            for edge in ordered_edges
        )
        parents = tuple(
            ParentEvidenceCandidate(
                parent_candidate=parent,
                parent_depth=(
                    self._expected_child_depth - 1
                ),
                source_edge_count=parent_counts[parent],
                parent_ordinal=ordinal,
            )
            for ordinal, parent in enumerate(
                sorted(parent_counts),
                start=1,
            )
        )

        return CandidateParentLattice(
            edges=ordered_edges,
            parents=parents,
            child_count=len(canonical_children),
            edge_count=len(ordered_edges),
            unique_parent_count=len(parents),
        )

    def _parse(
        self,
        candidate: str,
    ) -> dict[str, str]:
        components = self._parser.parse(candidate)
        for name, value in components.items():
            if (
                "__" in name
                or "=" in name
                or "__" in value
                or "=" in value
            ):
                raise ValueError(
                    "Candidate contains a reserved delimiter"
                )
        return components

    def _validate_child(
        self,
        *,
        candidate: str,
        components: Mapping[str, str],
    ) -> None:
        for name, value in self._base_filters.items():
            if components.get(name) != value:
                raise ValueError(
                    "Candidate does not preserve base filter "
                    f"{name!r}: {candidate!r}"
                )

        nonbase_depth = len(
            set(components) - set(self._base_filters)
        )
        if nonbase_depth != self._expected_child_depth:
            raise ValueError(
                "Candidate has unexpected non-base depth: "
                f"{candidate!r}"
            )
