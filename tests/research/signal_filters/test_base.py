from __future__ import annotations

import pandas as pd
import pytest

from src.research.signal_filters.base import SignalFilter
from src.research.signals.models import (
    ForwardOutcome,
    SignalEvent,
    SignalObservation,
)


class SessionSignalFilter(SignalFilter):
    name = "session"

    def matches(
        self,
        observation: SignalObservation,
    ) -> bool:
        metadata = observation.event.metadata or {}

        return metadata.get("session") == "London"


def make_observation(
    *,
    session: str,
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
            },
        ),
        outcome=ForwardOutcome(
            timestamp=timestamp,
            value=0.5,
            horizon=12,
        ),
    )


def test_filter_returns_only_matching_observations() -> None:
    signal_filter = SessionSignalFilter()

    observations = [
        make_observation(
            session="Asia",
        ),
        make_observation(
            session="London",
        ),
        make_observation(
            session="NewYork",
        ),
    ]

    result = signal_filter.filter(
        observations
    )

    assert result == [
        observations[1],
    ]


def test_filter_preserves_input_order() -> None:
    signal_filter = SessionSignalFilter()

    first = make_observation(
        session="London",
    )
    second = make_observation(
        session="London",
    )

    result = signal_filter.filter(
        [
            first,
            second,
        ]
    )

    assert result == [
        first,
        second,
    ]


def test_base_matches_is_abstract() -> None:
    with pytest.raises(
        TypeError,
    ):
        SignalFilter()
