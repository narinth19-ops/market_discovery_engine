import pandas as pd
import pytest

from src.research.statistics.validation.ranking_validation import (
    RankingValidationAdapter,
)
from src.research.statistics.validation.result import (
    StatisticalValidationResult,
)


def test_adapter_returns_statistical_validation_result() -> None:
    outcomes = pd.Series(
        [
            0.5,
            0.8,
            0.2,
            1.0,
            0.4,
        ]
    )

    adapter = RankingValidationAdapter()

    result = adapter.validate_candidate(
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


def test_adapter_does_not_modify_outcomes() -> None:
    outcomes = pd.Series(
        [
            0.1,
            0.2,
            0.3,
        ]
    )

    original = outcomes.copy(deep=True)

    adapter = RankingValidationAdapter()

    adapter.validate_candidate(
        candidate="candidate_a",
        outcomes=outcomes,
    )

    pd.testing.assert_series_equal(
        outcomes,
        original,
    )


def test_adapter_rejects_empty_candidate() -> None:
    outcomes = pd.Series(
        [
            0.1,
            0.2,
        ]
    )

    adapter = RankingValidationAdapter()

    with pytest.raises(ValueError):
        adapter.validate_candidate(
            candidate="",
            outcomes=outcomes,
        )


def test_adapter_rejects_invalid_outcomes() -> None:
    outcomes = pd.Series(
        dtype=float,
    )

    adapter = RankingValidationAdapter()

    with pytest.raises(ValueError):
        adapter.validate_candidate(
            candidate="candidate_a",
            outcomes=outcomes,
        )


def test_adapter_is_stateless() -> None:
    adapter = RankingValidationAdapter()

    assert vars(adapter) == {}
