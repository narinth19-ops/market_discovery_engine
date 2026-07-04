import pandas as pd

from src.research.candidate import Candidate
from src.research.walk_forward.candidate_walk_forward import (
    CandidateWalkForward,
    CandidateWalkForwardResult,
)


def test_candidate_walk_forward_evaluates_candidate_across_years():
    candidate = Candidate(
        name="session=Asia",
        filters={"session": "Asia"},
    )

    yearly_observations = [
        pd.DataFrame(
            {
                "session": ["Asia", "Asia", "London"],
                "r_multiple": [1.0, -0.5, 2.0],
            }
        ),
        pd.DataFrame(
            {
                "session": ["Asia", "London"],
                "r_multiple": [2.0, -1.0],
            }
        ),
    ]

    result = CandidateWalkForward().evaluate(
        candidate=candidate,
        yearly_observations=yearly_observations,
    )

    assert isinstance(result, CandidateWalkForwardResult)
    assert result.candidate == candidate
    assert len(result.yearly_results) == 2

    assert result.yearly_results[0].trades == 2
    assert result.yearly_results[0].profit_factor == 2.0
    assert result.yearly_results[0].expectancy == 0.25

    assert result.yearly_results[1].trades == 1
    assert result.yearly_results[1].profit_factor == float("inf")
    assert result.yearly_results[1].expectancy == 2.0


def test_candidate_walk_forward_total_trades():
    candidate = Candidate(
        name="session=Asia",
        filters={"session": "Asia"},
    )

    yearly_observations = [
        pd.DataFrame(
            {
                "session": ["Asia", "Asia"],
                "r_multiple": [1.0, -1.0],
            }
        ),
        pd.DataFrame(
            {
                "session": ["Asia"],
                "r_multiple": [1.0],
            }
        ),
    ]

    result = CandidateWalkForward().evaluate(
        candidate=candidate,
        yearly_observations=yearly_observations,
    )

    assert result.total_trades == 3


def test_candidate_walk_forward_average_expectancy_ignores_empty_years():
    candidate = Candidate(
        name="session=Asia",
        filters={"session": "Asia"},
    )

    yearly_observations = [
        pd.DataFrame(
            {
                "session": ["London"],
                "r_multiple": [1.0],
            }
        ),
        pd.DataFrame(
            {
                "session": ["Asia"],
                "r_multiple": [2.0],
            }
        ),
    ]

    result = CandidateWalkForward().evaluate(
        candidate=candidate,
        yearly_observations=yearly_observations,
    )

    assert result.average_expectancy == 2.0


def test_candidate_walk_forward_returns_zero_metrics_when_no_trades():
    candidate = Candidate(
        name="session=Asia",
        filters={"session": "Asia"},
    )

    yearly_observations = [
        pd.DataFrame(
            {
                "session": ["London"],
                "r_multiple": [1.0],
            }
        )
    ]

    result = CandidateWalkForward().evaluate(
        candidate=candidate,
        yearly_observations=yearly_observations,
    )

    assert result.total_trades == 0
    assert result.average_profit_factor == 0.0
    assert result.average_expectancy == 0.0
