from __future__ import annotations

import pandas as pd

from src.research.candidate.candidate_coverage_validator import (
    CandidateCoverageValidator,
)
from src.research.candidate.generator import Candidate


def test_candidate_coverage_reports_candidates_with_results() -> None:
    validator = CandidateCoverageValidator()

    report = validator.validate(
        candidates=[
            Candidate(
                name="A",
                filters={},
            ),
            Candidate(
                name="B",
                filters={},
            ),
        ],
        walk_forward_results=pd.DataFrame(
            {
                "candidate": [
                    "A",
                    "B",
                ]
            }
        ),
    )

    assert report.total_candidates == 2
    assert report.candidates_with_results == 2
    assert report.candidates_without_results == 0


def test_candidate_coverage_reports_missing_results() -> None:
    validator = CandidateCoverageValidator()

    report = validator.validate(
        candidates=[
            Candidate(
                name="A",
                filters={},
            ),
            Candidate(
                name="B",
                filters={},
            ),
            Candidate(
                name="C",
                filters={},
            ),
        ],
        walk_forward_results=pd.DataFrame(
            {
                "candidate": [
                    "A",
                    "C",
                ]
            }
        ),
    )

    assert report.total_candidates == 3
    assert report.candidates_with_results == 2
    assert report.candidates_without_results == 1


def test_candidate_coverage_handles_empty_walk_forward_results() -> None:
    validator = CandidateCoverageValidator()

    report = validator.validate(
        candidates=[
            Candidate(
                name="A",
                filters={},
            ),
        ],
        walk_forward_results=pd.DataFrame(
            columns=[
                "candidate",
            ]
        ),
    )

    assert report.total_candidates == 1
    assert report.candidates_with_results == 0
    assert report.candidates_without_results == 1


def test_candidate_coverage_uses_artifact_candidate_name_not_canonical_identity(
) -> None:
    validator = CandidateCoverageValidator()

    report = validator.validate(
        candidates=[
            Candidate(
                name=(
                    "parkinson_volatility_regime=high"
                    "__atr_regime=high"
                ),
                filters={
                    "parkinson_volatility_regime": "high",
                    "atr_regime": "high",
                },
            ),
        ],
        walk_forward_results=pd.DataFrame(
            {
                "candidate": [
                    "parkinson_volatility_regime=high"
                    "__atr_regime=high",
                ]
            }
        ),
    )

    assert report.total_candidates == 1
    assert report.candidates_with_results == 1
    assert report.candidates_without_results == 0
