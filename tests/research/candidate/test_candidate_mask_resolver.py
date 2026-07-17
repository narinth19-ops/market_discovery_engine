from __future__ import annotations

from unittest.mock import Mock

import pandas as pd

from src.research.candidate.candidate_mask_resolver import (
    CandidateMaskResolver,
)


def test_resolve_uses_prefix_state_with_atomic_mask_index() -> None:
    observations = pd.DataFrame(
        {
            "session": [
                "Asia",
                "London",
                "Asia",
            ],
            "atr_regime": [
                "high",
                "high",
                "low",
            ],
        }
    )

    expected_mask = pd.Series(
        [True, False, False],
        index=observations.index,
    )

    mask_index = Mock()
    prefix_mask_state = Mock()
    prefix_mask_state.get.return_value = expected_mask

    resolver = CandidateMaskResolver()

    result = resolver.resolve(
        observations=observations,
        filters=(
            ("session", "Asia"),
            ("atr_regime", "high"),
        ),
        mask_index=mask_index,
        prefix_mask_state=prefix_mask_state,
    )

    pd.testing.assert_series_equal(
        result,
        expected_mask,
    )

    prefix_mask_state.get.assert_called_once_with(
        observations=observations,
        filters=(
            ("session", "Asia"),
            ("atr_regime", "high"),
        ),
        atomic_mask_index=mask_index,
    )

    mask_index.get.assert_not_called()


def test_resolve_combines_atomic_masks_from_mask_index() -> None:
    observations = pd.DataFrame(
        {
            "session": [
                "Asia",
                "London",
                "Asia",
            ],
            "atr_regime": [
                "high",
                "high",
                "low",
            ],
        }
    )

    session_mask = pd.Series(
        [True, False, True],
        index=observations.index,
    )
    atr_mask = pd.Series(
        [True, True, False],
        index=observations.index,
    )

    mask_index = Mock()
    mask_index.get.side_effect = [
        session_mask,
        atr_mask,
    ]

    resolver = CandidateMaskResolver()

    result = resolver.resolve(
        observations=observations,
        filters=(
            ("session", "Asia"),
            ("atr_regime", "high"),
        ),
        mask_index=mask_index,
    )

    expected = pd.Series(
        [True, False, False],
        index=observations.index,
    )

    pd.testing.assert_series_equal(
        result,
        expected,
    )

    assert mask_index.get.call_count == 2

    mask_index.get.assert_any_call(
        observations=observations,
        column="session",
        value="Asia",
    )
    mask_index.get.assert_any_call(
        observations=observations,
        column="atr_regime",
        value="high",
    )

    pd.testing.assert_series_equal(
        session_mask,
        pd.Series(
            [True, False, True],
            index=observations.index,
        ),
    )


def test_resolve_builds_mask_from_dataframe_without_optimization() -> None:
    observations = pd.DataFrame(
        {
            "session": [
                "Asia",
                "London",
                "Asia",
            ],
            "atr_regime": [
                "high",
                "high",
                "low",
            ],
        }
    )

    resolver = CandidateMaskResolver()

    result = resolver.resolve(
        observations=observations,
        filters=(
            ("session", "Asia"),
            ("atr_regime", "high"),
        ),
    )

    expected = pd.Series(
        [True, False, False],
        index=observations.index,
    )

    pd.testing.assert_series_equal(
        result,
        expected,
    )


def test_resolve_stops_atomic_lookups_when_mask_is_empty() -> None:
    observations = pd.DataFrame(
        {
            "session": [
                "Asia",
                "London",
                "NewYork",
            ],
            "atr_regime": [
                "high",
                "medium",
                "low",
            ],
            "weekday": [
                "Monday",
                "Tuesday",
                "Wednesday",
            ],
        }
    )

    empty_mask = pd.Series(
        [False, False, False],
        index=observations.index,
    )

    mask_index = Mock()
    mask_index.get.return_value = empty_mask

    resolver = CandidateMaskResolver()

    result = resolver.resolve(
        observations=observations,
        filters=(
            ("session", "Asia"),
            ("atr_regime", "high"),
            ("weekday", "Monday"),
        ),
        mask_index=mask_index,
    )

    pd.testing.assert_series_equal(
        result,
        empty_mask,
    )

    mask_index.get.assert_called_once_with(
        observations=observations,
        column="session",
        value="Asia",
    )
