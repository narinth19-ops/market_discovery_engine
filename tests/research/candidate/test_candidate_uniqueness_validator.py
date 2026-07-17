from __future__ import annotations

from src.research.candidate.candidate_uniqueness_validator import (
    CandidateUniquenessValidator,
)
from src.research.candidate.generator import Candidate


def test_candidate_uniqueness_validator_reports_unique_candidates() -> None:
    validator = CandidateUniquenessValidator()

    report = validator.validate(
        [
            Candidate(
                name="A",
                filters={},
            ),
            Candidate(
                name="B",
                filters={},
            ),
        ]
    )

    assert report.total_candidates == 2
    assert report.unique_candidates == 2
    assert report.duplicate_candidates == 0


def test_candidate_uniqueness_validator_reports_duplicates() -> None:
    validator = CandidateUniquenessValidator()

    report = validator.validate(
        [
            Candidate(
                name="A",
                filters={},
            ),
            Candidate(
                name="A",
                filters={},
            ),
            Candidate(
                name="B",
                filters={},
            ),
        ]
    )

    assert report.total_candidates == 3
    assert report.unique_candidates == 2
    assert report.duplicate_candidates == 1


def test_candidate_uniqueness_validator_handles_empty_candidates() -> None:
    validator = CandidateUniquenessValidator()

    report = validator.validate([])

    assert report.total_candidates == 0
    assert report.unique_candidates == 0
    assert report.duplicate_candidates == 0
