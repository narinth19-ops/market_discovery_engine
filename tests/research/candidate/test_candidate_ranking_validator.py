from __future__ import annotations

import pandas as pd
import pytest

from src.research.candidate.candidate_ranking_validator import (
    CandidateRankingValidator,
)


def test_candidate_ranking_validator_reports_valid_ranking_reference() -> None:
    validator = CandidateRankingValidator()

    report = validator.validate(
        walk_forward_results=pd.DataFrame(
            {
                "candidate": [
                    "A",
                    "B",
                    "C",
                ]
            }
        ),
        ranking_results=pd.DataFrame(
            {
                "candidate": [
                    "A",
                    "C",
                ]
            }
        ),
    )

    assert report.ranking_candidates == 2
    assert report.walk_forward_candidates == 3
    assert report.missing_walk_forward_candidates == 0
    assert report.duplicate_ranking_candidates == 0


def test_candidate_ranking_validator_reports_missing_walk_forward_candidates() -> None:
    validator = CandidateRankingValidator()

    report = validator.validate(
        walk_forward_results=pd.DataFrame(
            {
                "candidate": [
                    "A",
                    "B",
                ]
            }
        ),
        ranking_results=pd.DataFrame(
            {
                "candidate": [
                    "A",
                    "C",
                ]
            }
        ),
    )

    assert report.ranking_candidates == 2
    assert report.walk_forward_candidates == 2
    assert report.missing_walk_forward_candidates == 1
    assert report.duplicate_ranking_candidates == 0


def test_candidate_ranking_validator_reports_duplicate_ranking_candidates() -> None:
    validator = CandidateRankingValidator()

    report = validator.validate(
        walk_forward_results=pd.DataFrame(
            {
                "candidate": [
                    "A",
                    "B",
                ]
            }
        ),
        ranking_results=pd.DataFrame(
            {
                "candidate": [
                    "A",
                    "A",
                    "B",
                ]
            }
        ),
    )

    assert report.ranking_candidates == 3
    assert report.walk_forward_candidates == 2
    assert report.missing_walk_forward_candidates == 0
    assert report.duplicate_ranking_candidates == 1


def test_candidate_ranking_validator_requires_candidate_columns() -> None:
    validator = CandidateRankingValidator()

    with pytest.raises(
        ValueError,
        match="candidate",
    ):
        validator.validate(
            walk_forward_results=pd.DataFrame(
                {
                    "wrong": ["A"],
                }
            ),
            ranking_results=pd.DataFrame(
                {
                    "candidate": ["A"],
                }
            ),
        )
