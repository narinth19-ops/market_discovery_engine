from __future__ import annotations

from dataclasses import dataclass

from src.research.candidate.generator import Candidate, CandidateGenerator
from src.research.candidate.registry import CandidateDimensionRegistry


@dataclass
class CandidateBuilder:
    registry: CandidateDimensionRegistry
    generator: CandidateGenerator

    def build(
        self,
        include_single_dimension: bool = False,
        max_depth: int | None = None,
    ) -> list[Candidate]:
        return self.generator.generate(
            dimensions=self.registry.get_dimensions(),
            include_single_dimension=include_single_dimension,
            max_depth=max_depth,
        )
