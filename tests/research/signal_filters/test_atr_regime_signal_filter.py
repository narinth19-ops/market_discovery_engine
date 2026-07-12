from __future__ import annotations

import pandas as pd

from src.research.signal_filters.atr_regime_signal_filter import (
    ATRRegimeSignalFilter,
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
    atr_regime: str,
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
                "atr_regime": atr_regime,
            },
        ),
        outcome=ForwardOutcome(
            timestamp=timestamp,
            value=0.5,
            horizon=12,
        ),
    )


def test_matches_same_regime() -> None:
    signal_filter = ATRRegimeSignalFilter(
        FilterValue(
            dimension="atr_regime",
            value="high_atr",
        )
    )

    assert signal_filter.matches(
        make_observation(
            "high_atr",
        )
    )


def test_rejects_different_regime() -> None:
    signal_filter = ATRRegimeSignalFilter(
        FilterValue(
            dimension="atr_regime",
            value="high_atr",
        )
    )

    assert not signal_filter.matches(
        make_observation(
            "low_atr",
        )
    )


def test_filter_returns_only_matching_regime() -> None:
    signal_filter = ATRRegimeSignalFilter(
        FilterValue(
            dimension="atr_regime",
            value="mid_atr",
        )
    )

    observations = [
        make_observation(
            "low_atr",
        ),
        make_observation(
            "mid_atr",
        ),
        make_observation(
            "high_atr",
        ),
    ]

    result = signal_filter.filter(
        observations
    )

    assert result == [
        observations[1],
    ]
