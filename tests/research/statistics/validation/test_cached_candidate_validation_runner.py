from __future__ import annotations

import pandas as pd

from src.research.statistics.validation.cached_candidate_validation_runner import (
    CachedCandidateValidationRunner,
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
            outcomes.tolist(),
        )

        return "validated"


def test_cached_runner_uses_candidate_outcomes():
    validator = FakeValidator()

    runner = CachedCandidateValidationRunner(
        validator=validator,
    )

    cache = pd.DataFrame(
        {
            "candidate": [
                "session=london",
                "session=london",
                "session=asia",
            ],
            "outcome_value": [
                1.0,
                -0.5,
                2.0,
            ],
        }
    )

    result = runner.validate(
        candidate="session=london",
        outcome_cache=cache,
    )

    assert result == "validated"

    assert validator.received == (
        "session=london",
        [
            1.0,
            -0.5,
        ],
    )


def test_cached_runner_rejects_empty_candidate_outcomes():
    validator = FakeValidator()

    runner = CachedCandidateValidationRunner(
        validator=validator,
    )

    cache = pd.DataFrame(
        {
            "candidate": [
                "session=london",
            ],
            "outcome_value": [
                1.0,
            ],
        }
    )

    result = runner.validate(
        candidate="session=asia",
        outcome_cache=cache,
    )

    assert result is None
