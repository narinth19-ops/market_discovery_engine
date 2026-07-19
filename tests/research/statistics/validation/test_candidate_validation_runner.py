from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.research.candidate.generator import Candidate
from src.research.statistics.validation.result import (
    StatisticalValidationResult,
)
from src.research.statistics.validation.candidate_validation_runner import (
    CandidateValidationRunner,
)


class FakeExtractor:
    def extract(self, candidate, repository):
        return pd.Series(
            [
                1.0,
                -1.0,
                1.0,
            ]
        )


class FakeValidator:
    def __init__(self):
        self.received = None

    def validate(
        self,
        candidate,
        outcomes,
        *,
        min_samples=1,
    ):
        self.received = (
            candidate,
            outcomes,
            min_samples,
        )

        return StatisticalValidationResult(
            candidate=candidate,
            sample_size=len(outcomes),
        )


def test_runner_connects_extractor_and_validator():
    validator = FakeValidator()

    runner = CandidateValidationRunner(
        extractor=FakeExtractor(),
        validator=validator,
    )

    candidate = Candidate(
        name="session=London",
        filters={
            "session": "London",
        },
    )

    result = runner.validate(
        candidate,
        repository=object(),
        min_samples=3,
    )

    assert isinstance(
        result,
        StatisticalValidationResult,
    )

    assert result.candidate == "session=London"

    assert validator.received[0] == "session=London"
    assert validator.received[2] == 3


def test_runner_defaults_to_walk_forward_outcome_extractor():
    from src.research.statistics.validation.walk_forward_candidate_outcome_extractor import (
        WalkForwardCandidateOutcomeExtractor,
    )

    runner = CandidateValidationRunner()

    assert isinstance(
        runner._extractor,
        WalkForwardCandidateOutcomeExtractor,
    )
