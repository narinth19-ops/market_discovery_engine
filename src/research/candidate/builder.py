from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping

from src.research.candidate.generator import (
    Candidate,
    CandidateGenerator,
)
from src.research.candidate.registry import (
    CandidateDimensionRegistry,
)
from src.research.candidate.canonical import (
    canonical_candidate_name,
)


@dataclass
class CandidateBuilder:
    registry: CandidateDimensionRegistry
    generator: CandidateGenerator
    base_filters: Mapping[str, Any] = field(
        default_factory=dict
    )

    def build(
        self,
        include_single_dimension: bool = False,
        max_depth: int | None = None,
    ) -> list[Candidate]:

        dimensions = self.registry.get_dimensions()

        constrained_dimensions = {
            name: (
                [self.base_filters[name]]
                if name in self.base_filters
                else values
            )
            for name, values in dimensions.items()
        }

        candidates = self.generator.generate(
            dimensions=constrained_dimensions,
            include_single_dimension=include_single_dimension,
            max_depth=max_depth,
        )

        if not self.base_filters:
            return candidates

        merged_candidates = [
            Candidate(
                name=self._merge_name(
                    candidate
                ),
                filters={
                    **candidate.filters,
                    **self.base_filters,
                },
            )
            for candidate in candidates
        ]

        unique_candidates: dict[str, Candidate] = {}

        for candidate in merged_candidates:
            identity = canonical_candidate_name(
                candidate.filters,
                candidate.name,
            )

            unique_candidates.setdefault(
                identity,
                candidate,
            )

        return list(
            unique_candidates.values()
        )

    def _merge_name(
        self,
        candidate: Candidate,
    ) -> str:
        filters = {
            **candidate.filters,
            **self.base_filters,
        }

        return "__".join(
            f"{key}={value}"
            for key, value in filters.items()
        )
