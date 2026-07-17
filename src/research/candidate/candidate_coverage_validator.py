from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import pandas as pd

from src.research.candidate.generator import Candidate


@dataclass(frozen=True)
class CandidateCoverageReport:
    total_candidates: int
    candidates_with_results: int
    candidates_without_results: int


class CandidateCoverageValidator:
    def validate(
        self,
        candidates: Sequence[Candidate],
        walk_forward_results: pd.DataFrame,
    ) -> CandidateCoverageReport:
        if "candidate" not in walk_forward_results.columns:
            raise ValueError(
                "Missing required walk-forward column: candidate"
            )

        candidate_names = {
            candidate.name
            for candidate in candidates
        }

        result_names = set(
            walk_forward_results["candidate"]
        )

        candidates_with_results = (
            candidate_names
            & result_names
        )

        return CandidateCoverageReport(
            total_candidates=len(candidate_names),
            candidates_with_results=len(
                candidates_with_results
            ),
            candidates_without_results=(
                len(candidate_names)
                - len(candidates_with_results)
            ),
        )
