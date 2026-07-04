from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Sequence

from src.research.candidate.builder import CandidateBuilder
from src.research.candidate.generator import Candidate


class CandidateSource(ABC):
    @abstractmethod
    def get_candidates(self) -> list[Candidate]:
        raise NotImplementedError


@dataclass
class StaticCandidateSource(CandidateSource):
    candidates: Sequence[Candidate]

    def get_candidates(self) -> list[Candidate]:
        return list(self.candidates)


@dataclass
class DiscoveryCandidateSource(CandidateSource):
    builder: CandidateBuilder
    include_single_dimension: bool = False
    max_depth: int | None = None

    def get_candidates(self) -> list[Candidate]:
        return self.builder.build(
            include_single_dimension=self.include_single_dimension,
            max_depth=self.max_depth,
        )
