from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from src.research.candidate.generator import Candidate
from src.research.observations.repository import (
    ObservationCacheRepository,
)
from src.research.statistics.validation.candidate_outcome_extractor import (
    CandidateOutcomeExtractor,
)


class FakeRepository:
    def __init__(self, years):
        self._years = years

    def iter_years(self):
        yield from self._years


def test_extract_candidate_outcomes_from_single_year():
    repository = FakeRepository(
        [
            (
                2015,
                pd.DataFrame(
                    {
                        "session": [
                            "London",
                            "Asia",
                        ],
                        "outcome_value": [
                            1.0,
                            -1.0,
                        ],
                    }
                ),
            )
        ]
    )

    candidate = Candidate(
        name="session=London",
        filters={
            "session": "London",
        },
    )

    extractor = CandidateOutcomeExtractor()

    result = extractor.extract(
        candidate,
        repository,
    )

    assert result.tolist() == [1.0]


def test_extract_candidate_outcomes_from_multiple_years():
    repository = FakeRepository(
        [
            (
                2015,
                pd.DataFrame(
                    {
                        "session": ["London"],
                        "outcome_value": [1.0],
                    }
                ),
            ),
            (
                2016,
                pd.DataFrame(
                    {
                        "session": ["London"],
                        "outcome_value": [-1.0],
                    }
                ),
            ),
        ]
    )

    candidate = Candidate(
        name="session=London",
        filters={
            "session": "London",
        },
    )

    extractor = CandidateOutcomeExtractor()

    result = extractor.extract(
        candidate,
        repository,
    )

    assert result.tolist() == [1.0, -1.0]


def test_extract_returns_empty_series_when_candidate_has_no_rows():
    repository = FakeRepository(
        [
            (
                2015,
                pd.DataFrame(
                    {
                        "session": ["Asia"],
                        "outcome_value": [-1.0],
                    }
                ),
            )
        ]
    )

    candidate = Candidate(
        name="session=London",
        filters={
            "session": "London",
        },
    )

    extractor = CandidateOutcomeExtractor()

    result = extractor.extract(
        candidate,
        repository,
    )

    assert isinstance(result, pd.Series)
    assert result.empty
