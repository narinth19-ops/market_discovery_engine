from __future__ import annotations

import pandas as pd
import pytest

from src.research.signal_filters.base import SignalFilter
from src.research.signal_filters.composite_signal_filter import (
    CompositeSignalFilter,
)
from src.research.signals.models import (
    ForwardOutcome,
    SignalEvent,
    SignalObservation,
)


class MetadataSignalFilter(SignalFilter):
    def __init__(
        self,
        dimension: str,
        value: str,
    ) -> None:
        self.dimension = dimension
        self.value = value

    def matches(
        self,
        observation: SignalObservation,
    ) -> bool:
        metadata = observation.event.metadata or {}

        return (
            metadata.get(self.dimension)
            == self.value
        )


def make_observation(
    *,
    session: str,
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
                "session": session,
                "atr_regime": atr_regime,
            },
        ),
        outcome=ForwardOutcome(
            timestamp=timestamp,
            value=0.5,
            horizon=12,
        ),
    )


def test_matches_when_all_filters_match() -> None:
    signal_filter = CompositeSignalFilter(
        [
            MetadataSignalFilter(
                "session",
                "London",
            ),
            MetadataSignalFilter(
                "atr_regime",
                "high_atr",
            ),
        ]
    )

    observation = make_observation(
        session="London",
        atr_regime="high_atr",
    )

    assert signal_filter.matches(
        observation
    )


def test_rejects_when_any_filter_does_not_match() -> None:
    signal_filter = CompositeSignalFilter(
        [
            MetadataSignalFilter(
                "session",
                "London",
            ),
            MetadataSignalFilter(
                "atr_regime",
                "high_atr",
            ),
        ]
    )

    observation = make_observation(
        session="London",
        atr_regime="low_atr",
    )

    assert not signal_filter.matches(
        observation
    )


def test_filter_returns_only_observations_matching_all_filters() -> None:
    signal_filter = CompositeSignalFilter(
        [
            MetadataSignalFilter(
                "session",
                "London",
            ),
            MetadataSignalFilter(
                "atr_regime",
                "high_atr",
            ),
        ]
    )

    observations = [
        make_observation(
            session="Asia",
            atr_regime="high_atr",
        ),
        make_observation(
            session="London",
            atr_regime="high_atr",
        ),
        make_observation(
            session="London",
            atr_regime="low_atr",
        ),
    ]

    result = signal_filter.filter(
        observations
    )

    assert result == [
        observations[1],
    ]


def test_rejects_empty_filter_collection() -> None:
    with pytest.raises(
        ValueError,
        match="CompositeSignalFilter requires at least one filter",
    ):
        CompositeSignalFilter(
            []
        )
