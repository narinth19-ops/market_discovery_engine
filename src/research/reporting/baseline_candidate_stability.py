from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from src.research.candidate.parser import CandidateParser
from src.research.candidate.stability_analyzer import (
    CandidateStabilityAnalyzer,
)
from src.research.walk_forward.incremental import (
    IncrementalWalkForward,
)


@dataclass(frozen=True)
class BaselineCandidateStability:
    """
    Recovery workflow for baseline candidate stability measurement.

    This class will later orchestrate:
    candidate parsing ->
    walk forward ->
    stability analysis
    """

    def parse_candidate(
        self,
        candidate: str,
    ) -> dict[str, str]:
        return CandidateParser().parse(candidate)

    def run_candidate(
        self,
        *,
        candidate: str,
        observations_by_year,
    ):
        candidate_filter = self.parse_candidate(
            candidate
        )

        walk_forward = IncrementalWalkForward()

        yearly_observations = (
            observations_by_year.items()
            if isinstance(
                observations_by_year,
                dict,
            )
            else observations_by_year
        )

        for year, observations in yearly_observations:
            walk_forward.process_year(
                year=year,
                observations=observations,
                candidate_filter=candidate_filter,
            )

        result = walk_forward.finalize()

        if not result.empty:
            result.insert(
                0,
                "candidate",
                candidate,
            )

        return result


    def run_candidate_from_repository(
        self,
        *,
        candidate: str,
        repository,
        partial_forward_years: set[int] | None = None,
    ):
        candidate_filter = self.parse_candidate(
            candidate
        )

        walk_forward = IncrementalWalkForward()

        for year, observations in repository.iter_years():
            if (
                partial_forward_years
                and year in partial_forward_years
            ):
                continue

            walk_forward.process_year(
                year=year,
                observations=observations,
                candidate_filter=candidate_filter,
            )

        result = walk_forward.finalize()

        if not result.empty:
            result.insert(
                0,
                "candidate",
                candidate,
            )

        return result

    def build_stability_report(
        self,
        walk_forward,
    ):
        normalized = walk_forward.loc[
            :,
            [
                "candidate",
                "train_start_year",
                "train_end_year",
                "test_year",
                "mean_r",
                "count",
            ],
        ].copy()

        normalized["fold"] = (
            normalized["train_start_year"].astype(str)
            + "-"
            + normalized["train_end_year"].astype(str)
            + "->"
            + normalized["test_year"].astype(str)
        )

        normalized = normalized.rename(
            columns={
                "mean_r": "mean_outcome",
                "count": "sample_count",
            }
        )

        analyzer = CandidateStabilityAnalyzer(
            candidate_columns=("candidate",),
            fold_column="fold",
            outcome_column="mean_outcome",
            sample_count_column="sample_count",
        )

        return analyzer.analyze(
            normalized[
                [
                    "candidate",
                    "fold",
                    "mean_outcome",
                    "sample_count",
                ]
            ]
        )

    def run_registry(
        self,
        *,
        registry,
        repository,
        partial_forward_years: set[int] | None = None,
    ):
        reports = []

        for candidate in registry["candidate"]:
            walk_forward = (
                self.run_candidate_from_repository(
                    candidate=candidate,
                    repository=repository,
                    partial_forward_years=partial_forward_years,
                )
            )

            if walk_forward.empty:
                continue

            stability = (
                self.build_stability_report(
                    walk_forward
                )
            )

            reports.append(
                stability
            )

        if not reports:
            return self.build_stability_report(
                walk_forward
            )

        return pd.concat(
            reports,
            ignore_index=True,
        )
