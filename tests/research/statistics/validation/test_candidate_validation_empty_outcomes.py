from __future__ import annotations

import pandas as pd

from src.research.candidate.generator import Candidate
from src.research.statistics.validation.candidate_validation_runner import (
    CandidateValidationRunner,
)
from src.research.statistics.validation.result import (
    StatisticalValidationResult,
)


class EmptyExtractor:
    def extract(self, candidate, repository):
        return pd.Series(dtype=float)


class FakeValidator:
    def validate(
        self,
        candidate,
        outcomes,
        *,
        min_samples=1,
    ):
        return StatisticalValidationResult(
            candidate=candidate,
            sample_size=len(outcomes),
        )


def test_candidate_validation_runner_handles_empty_walk_forward_outcomes():
    runner = CandidateValidationRunner(
        extractor=EmptyExtractor(),
        validator=FakeValidator(),
    )

    candidate = Candidate(
        name="session=Asia",
        filters={
            "session": "Asia",
        },
    )

    result = runner.validate(
        candidate,
        repository=object(),
    )

    assert result.sample_size == 0
    assert result.candidate == "session=Asia"
