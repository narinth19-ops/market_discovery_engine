import math

import pandas as pd
import pytest

from src.research.candidate import Candidate, CandidateEvaluator, CandidateResult


def test_evaluate_candidate_metrics():
    observations = pd.DataFrame(
        {
            "session": ["Asia", "Asia", "London", "Asia"],
            "weekday": ["Monday", "Monday", "Monday", "Tuesday"],
            "r_multiple": [1.0, -0.5, 2.0, -1.0],
        }
    )

    candidate = Candidate(
        name="session=Asia__weekday=Monday",
        filters={"session": "Asia", "weekday": "Monday"},
    )

    result = CandidateEvaluator().evaluate(observations, candidate)

    assert result == CandidateResult(
        candidate=candidate,
        trades=2,
        win_rate=0.5,
        profit_factor=2.0,
        expectancy=0.25,
    )


def test_evaluate_candidate_with_no_matching_trades():
    observations = pd.DataFrame(
        {
            "session": ["London"],
            "weekday": ["Monday"],
            "r_multiple": [1.0],
        }
    )

    candidate = Candidate(
        name="session=Asia",
        filters={"session": "Asia"},
    )

    result = CandidateEvaluator().evaluate(observations, candidate)

    assert result == CandidateResult(
        candidate=candidate,
        trades=0,
        win_rate=0.0,
        profit_factor=0.0,
        expectancy=0.0,
    )


def test_evaluate_candidate_with_only_wins_has_infinite_profit_factor():
    observations = pd.DataFrame(
        {
            "session": ["Asia", "Asia"],
            "r_multiple": [1.0, 2.0],
        }
    )

    candidate = Candidate(
        name="session=Asia",
        filters={"session": "Asia"},
    )

    result = CandidateEvaluator().evaluate(observations, candidate)

    assert result.trades == 2
    assert result.win_rate == 1.0
    assert math.isinf(result.profit_factor)
    assert result.expectancy == 1.5


def test_evaluate_candidate_with_only_losses_has_zero_profit_factor():
    observations = pd.DataFrame(
        {
            "session": ["Asia", "Asia"],
            "r_multiple": [-1.0, -0.5],
        }
    )

    candidate = Candidate(
        name="session=Asia",
        filters={"session": "Asia"},
    )

    result = CandidateEvaluator().evaluate(observations, candidate)

    assert result.trades == 2
    assert result.win_rate == 0.0
    assert result.profit_factor == 0.0
    assert result.expectancy == -0.75


def test_evaluate_requires_r_multiple_column():
    observations = pd.DataFrame(
        {
            "session": ["Asia"],
            "value": [1.0],
        }
    )

    candidate = Candidate(
        name="session=Asia",
        filters={"session": "Asia"},
    )

    with pytest.raises(KeyError):
        CandidateEvaluator().evaluate(observations, candidate)
