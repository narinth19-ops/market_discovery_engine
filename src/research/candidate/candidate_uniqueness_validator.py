from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from src.research.candidate.generator import Candidate


@dataclass(frozen=True)
class CandidateUniquenessReport:
    total_candidates: int
    unique_candidates: int
    duplicate_candidates: int


class CandidateUniquenessValidator:
    def validate(
        self,
        candidates: Sequence[Candidate],
    ) -> CandidateUniquenessReport:
        names = [
            candidate.name
            for candidate in candidates
        ]

        total_candidates = len(names)
        unique_candidates = len(set(names))

        return CandidateUniquenessReport(
            total_candidates=total_candidates,
            unique_candidates=unique_candidates,
            duplicate_candidates=(
                total_candidates - unique_candidates
            ),
        )
