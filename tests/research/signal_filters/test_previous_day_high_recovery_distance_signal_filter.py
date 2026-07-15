from __future__ import annotations

import pandas as pd

from src.research.signal_filters.previous_day_high_recovery_distance_signal_filter import (
    PreviousDayHighRecoveryDistanceSignalFilter,
)


def test_previous_day_high_recovery_distance_signal_filter_matches_expected_value() -> None:
    row = pd.Series(
        {
            "previous_day_high_recovery_distance": "large",
        }
    )

    assert (
        PreviousDayHighRecoveryDistanceSignalFilter("large").matches(row)
        is True
    )


def test_previous_day_high_recovery_distance_signal_filter_rejects_other_value() -> None:
    row = pd.Series(
        {
            "previous_day_high_recovery_distance": "small",
        }
    )

    assert (
        PreviousDayHighRecoveryDistanceSignalFilter("large").matches(row)
        is False
    )


def test_previous_day_high_recovery_distance_signal_filter_requires_column() -> None:
    row = pd.Series({})

    try:
        PreviousDayHighRecoveryDistanceSignalFilter("large").matches(row)
    except ValueError as error:
        assert "previous_day_high_recovery_distance" in str(error)
    else:
        raise AssertionError("Expected ValueError")


def test_default_registry_resolves_previous_day_high_recovery_distance_signal_filter() -> None:
    from src.research.signal_filters.builtin import create_default_registry

    registry = create_default_registry()

    assert registry.resolve(
        "previous_day_high_recovery_distance"
    ) is PreviousDayHighRecoveryDistanceSignalFilter
