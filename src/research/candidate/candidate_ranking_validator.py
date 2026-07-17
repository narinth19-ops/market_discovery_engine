from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class CandidateRankingReport:
    ranking_candidates: int
    walk_forward_candidates: int
    missing_walk_forward_candidates: int
    duplicate_ranking_candidates: int


class CandidateRankingValidator:
    def validate(
        self,
        walk_forward_results: pd.DataFrame,
        ranking_results: pd.DataFrame,
    ) -> CandidateRankingReport:
        required_column = "candidate"

        if required_column not in walk_forward_results.columns:
            raise ValueError(
                "Missing required walk-forward column: candidate"
            )

        if required_column not in ranking_results.columns:
            raise ValueError(
                "Missing required ranking column: candidate"
            )

        walk_forward_candidates = set(
            walk_forward_results["candidate"]
        )

        ranking_series = ranking_results["candidate"]

        ranking_candidates = len(ranking_series)

        ranking_unique_candidates = set(
            ranking_series
        )

        missing_walk_forward_candidates = len(
            ranking_unique_candidates
            - walk_forward_candidates
        )

        duplicate_ranking_candidates = (
            ranking_candidates
            - len(ranking_unique_candidates)
        )

        return CandidateRankingReport(
            ranking_candidates=ranking_candidates,
            walk_forward_candidates=len(
                walk_forward_candidates
            ),
            missing_walk_forward_candidates=(
                missing_walk_forward_candidates
            ),
            duplicate_ranking_candidates=(
                duplicate_ranking_candidates
            ),
        )
