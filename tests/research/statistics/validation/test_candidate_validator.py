import pandas as pd
import pytest

from src.research.statistics.validation.candidate_validator import (
    CandidateStatisticalValidator,
)
from src.research.statistics.validation.result import (
    StatisticalValidationResult,
)


def test_validator_returns_candidate_validation_result() -> None:
    outcomes = pd.Series(
        [
            0.5,
            0.8,
            0.2,
            1.0,
            0.4,
        ]
    )

    validator = CandidateStatisticalValidator()

    result = validator.validate(
        candidate="session=asia",
        outcomes=outcomes,
    )

    assert isinstance(
        result,
        StatisticalValidationResult,
    )

    assert result.candidate == "session=asia"

    assert 0 <= result.p_value <= 1

    assert result.methods_applied == (
        "one_sample_edge_test",
    )


def test_validator_does_not_modify_outcomes() -> None:
    outcomes = pd.Series(
        [
            0.1,
            0.2,
            0.3,
        ]
    )

    original = outcomes.copy(deep=True)

    validator = CandidateStatisticalValidator()

    validator.validate(
        candidate="test_candidate",
        outcomes=outcomes,
    )

    pd.testing.assert_series_equal(
        outcomes,
        original,
    )


def test_validator_rejects_empty_candidate() -> None:
    outcomes = pd.Series(
        [
            0.1,
            0.2,
        ]
    )

    validator = CandidateStatisticalValidator()

    with pytest.raises(ValueError):
        validator.validate(
            candidate="",
            outcomes=outcomes,
        )


def test_validator_rejects_invalid_outcomes() -> None:
    outcomes = pd.Series(
        dtype=float
    )

    validator = CandidateStatisticalValidator()

    with pytest.raises(ValueError):
        validator.validate(
            candidate="test_candidate",
            outcomes=outcomes,
        )


def test_validator_is_stateless() -> None:
    validator = CandidateStatisticalValidator()

    assert vars(validator) == {}


def test_validator_returns_validation_distribution_metrics() -> None:
    outcomes = pd.Series(
        [
            1.0,
            2.0,
            3.0,
        ]
    )

    validator = CandidateStatisticalValidator()

    result = validator.validate(
        candidate="session=london",
        outcomes=outcomes,
    )

    assert result.sample_size == 3
    assert result.mean_return == pytest.approx(2.0)
    assert result.effect_size == pytest.approx(2.0)


def test_validator_rejects_invalid_minimum_sample_size() -> None:
    outcomes = pd.Series(
        [
            0.1,
            0.2,
        ]
    )

    validator = CandidateStatisticalValidator()

    with pytest.raises(ValueError):
        validator.validate(
            candidate="candidate_a",
            outcomes=outcomes,
            min_samples=0,
        )


def test_validator_rejects_outcomes_below_minimum_sample_size() -> None:
    outcomes = pd.Series(
        [
            0.1,
            0.2,
        ]
    )

    validator = CandidateStatisticalValidator()

    with pytest.raises(ValueError):
        validator.validate(
            candidate="candidate_a",
            outcomes=outcomes,
            min_samples=3,
        )
