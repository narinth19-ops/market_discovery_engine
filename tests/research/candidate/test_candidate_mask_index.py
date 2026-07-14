from __future__ import annotations

import pandas as pd

from src.research.candidate.candidate_mask_index import (
    CandidateMaskIndex,
)


def test_get_returns_mask_for_atomic_candidate_filter() -> None:
    observations = pd.DataFrame(
        {
            "session": [
                "Asia",
                "London",
                "Asia",
                "NewYork",
            ],
        }
    )

    index = CandidateMaskIndex(observations)

    result = index.get(
        observations=observations,
        column="session",
        value="Asia",
    )

    expected = pd.Series(
        [True, False, True, False],
        index=observations.index,
        name="session",
    )

    pd.testing.assert_series_equal(
        result,
        expected,
    )


def test_reuses_mask_for_same_column_and_value() -> None:
    observations = pd.DataFrame(
        {
            "session": [
                "Asia",
                "London",
                "Asia",
            ],
        }
    )

    index = CandidateMaskIndex(observations)

    first = index.get(
        observations=observations,
        column="session",
        value="Asia",
    )
    second = index.get(
        observations=observations,
        column="session",
        value="Asia",
    )

    assert second is first


def test_does_not_retain_observation_dataframe() -> None:
    observations = pd.DataFrame(
        {
            "session": [
                "Asia",
                "London",
                "Asia",
            ],
        }
    )

    index = CandidateMaskIndex(observations)

    index.get(
        observations=observations,
        column="session",
        value="Asia",
    )

    assert all(
        value is not observations
        for value in vars(index).values()
    )


def test_unknown_column_raises_key_error() -> None:
    observations = pd.DataFrame(
        {
            "session": [
                "Asia",
                "London",
            ],
        }
    )

    index = CandidateMaskIndex(observations)

    try:
        index.get(
            observations=observations,
            column="atr_regime",
            value="high",
        )
    except KeyError as error:
        assert error.args == ("atr_regime",)
    else:
        raise AssertionError("Expected KeyError")
