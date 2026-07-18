from __future__ import annotations

import pandas as pd

from src.research.signal_filters.range_compression_regime_signal_filter import (
    RangeCompressionRegimeSignalFilter,
)
from src.research.signal_filters.filter_value import (
    FilterValue,
)
from src.research.signals.models import (
    ForwardOutcome,
    SignalEvent,
    SignalObservation,
)


def make_observation(
    range_compression_regime: str,
) -> SignalObservation:
    timestamp = pd.Timestamp(
        "2024-01-08 08:00:00"
    )

    return SignalObservation(
        event=SignalEvent(
            timestamp=timestamp,
            signal_name="breakout",
            direction=1,
            metadata={
                "range_compression_regime": range_compression_regime,
            },
        ),
        outcome=ForwardOutcome(
            timestamp=timestamp,
            value=0.5,
            horizon=12,
        ),
    )


def test_matches_same_regime() -> None:
    signal_filter = RangeCompressionRegimeSignalFilter(
        FilterValue(
            dimension="range_compression_regime",
            value="compressed",
        )
    )

    assert signal_filter.matches(
        make_observation(
            "compressed",
        )
    )


def test_rejects_different_regime() -> None:
    signal_filter = RangeCompressionRegimeSignalFilter(
        FilterValue(
            dimension="range_compression_regime",
            value="compressed",
        )
    )

    assert not signal_filter.matches(
        make_observation(
            "expanded",
        )
    )


def test_filter_returns_only_matching_regime() -> None:
    signal_filter = RangeCompressionRegimeSignalFilter(
        FilterValue(
            dimension="range_compression_regime",
            value="normal",
        )
    )

    observations = [
        make_observation(
            "expanded",
        ),
        make_observation(
            "normal",
        ),
        make_observation(
            "compressed",
        ),
    ]

    result = signal_filter.filter(
        observations
    )

    assert result == [
        observations[1],
    ]
