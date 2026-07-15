from __future__ import annotations

import pandas as pd

from src.research.signal_filters.previous_day_low_rejection_signal_filter import (
    PreviousDayLowRejectionSignalFilter,
)


def test_previous_day_low_rejection_signal_filter_matches_expected_value() -> None:
    row = pd.Series(
        {
            "previous_day_low_rejection": True,
        }
    )

    assert (
        PreviousDayLowRejectionSignalFilter(True).matches(row)
        is True
    )


def test_previous_day_low_rejection_signal_filter_rejects_other_value() -> None:
    row = pd.Series(
        {
            "previous_day_low_rejection": False,
        }
    )

    assert (
        PreviousDayLowRejectionSignalFilter(True).matches(row)
        is False
    )


def test_previous_day_low_rejection_signal_filter_requires_column() -> None:
    row = pd.Series({})

    try:
        PreviousDayLowRejectionSignalFilter(True).matches(row)
    except ValueError as error:
        assert "previous_day_low_rejection" in str(error)
    else:
        raise AssertionError("Expected ValueError")


def test_default_registry_resolves_previous_day_low_rejection_signal_filter() -> None:
    from src.research.signal_filters.builtin import create_default_registry

    registry = create_default_registry()

    assert registry.resolve(
        "previous_day_low_rejection"
    ) is PreviousDayLowRejectionSignalFilter
