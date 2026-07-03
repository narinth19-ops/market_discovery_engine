import pandas as pd
import pytest

from src.research.signals import (
    ForwardOutcome,
    SignalEvent,
    SignalObservation,
)


def test_signal_event_can_be_created() -> None:
    event = SignalEvent(
        timestamp=pd.Timestamp("2024-01-01 10:00:00"),
        signal_name="breakout",
        direction=1,
        metadata={"level": 2050.0},
    )

    assert event.signal_name == "breakout"
    assert event.direction == 1
    assert event.metadata == {"level": 2050.0}


def test_signal_event_rejects_invalid_direction() -> None:
    with pytest.raises(ValueError, match="direction"):
        SignalEvent(
            timestamp=pd.Timestamp("2024-01-01 10:00:00"),
            signal_name="breakout",
            direction=2,
        )


def test_forward_outcome_can_be_created() -> None:
    outcome = ForwardOutcome(
        timestamp=pd.Timestamp("2024-01-01 10:00:00"),
        value=0.005,
        horizon=12,
        metadata={"unit": "return"},
    )

    assert outcome.value == 0.005
    assert outcome.horizon == 12
    assert outcome.metadata == {"unit": "return"}


def test_forward_outcome_rejects_non_positive_horizon() -> None:
    with pytest.raises(ValueError, match="horizon"):
        ForwardOutcome(
            timestamp=pd.Timestamp("2024-01-01 10:00:00"),
            value=0.005,
            horizon=0,
        )


def test_signal_observation_joins_event_and_outcome() -> None:
    timestamp = pd.Timestamp("2024-01-01 10:00:00")

    event = SignalEvent(
        timestamp=timestamp,
        signal_name="breakout",
        direction=1,
    )

    outcome = ForwardOutcome(
        timestamp=timestamp,
        value=0.01,
        horizon=24,
    )

    observation = SignalObservation(event=event, outcome=outcome)

    assert observation.event == event
    assert observation.outcome == outcome


def test_signal_observation_requires_matching_timestamps() -> None:
    event = SignalEvent(
        timestamp=pd.Timestamp("2024-01-01 10:00:00"),
        signal_name="breakout",
        direction=1,
    )

    outcome = ForwardOutcome(
        timestamp=pd.Timestamp("2024-01-01 11:00:00"),
        value=0.01,
        horizon=24,
    )

    with pytest.raises(ValueError, match="timestamps"):
        SignalObservation(event=event, outcome=outcome)
