from __future__ import annotations

import pandas as pd

from src.research.signal_filters.filter_value import (
    FilterValue,
)
from src.research.signal_filters.parkinson_volatility_signal_filter import (
    ParkinsonVolatilitySignalFilter,
)
from src.research.signals.models import (
    ForwardOutcome,
    SignalEvent,
    SignalObservation,
)


def make_observation(
    regime: str,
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
                "parkinson_volatility_regime": regime,
            },
        ),
        outcome=ForwardOutcome(
            timestamp=timestamp,
            value=0.5,
            horizon=12,
        ),
    )


def test_matches_same_regime() -> None:
    signal_filter = ParkinsonVolatilitySignalFilter(
        FilterValue(
            dimension="parkinson_volatility_regime",
            value="high",
        )
    )

    assert signal_filter.matches(
        make_observation("high")
    )


def test_rejects_different_regime() -> None:
    signal_filter = ParkinsonVolatilitySignalFilter(
        FilterValue(
            dimension="parkinson_volatility_regime",
            value="high",
        )
    )

    assert not signal_filter.matches(
        make_observation("low")
    )


def test_filter_returns_only_matching_regime() -> None:
    signal_filter = ParkinsonVolatilitySignalFilter(
        FilterValue(
            dimension="parkinson_volatility_regime",
            value="mid",
        )
    )

    observations = [
        make_observation("low"),
        make_observation("mid"),
        make_observation("high"),
    ]

    assert signal_filter.filter(observations) == [
        observations[1],
    ]
