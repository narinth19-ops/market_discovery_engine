import pandas as pd

from src.research.signals import (
    ForwardOutcome,
    SignalEvent,
    SignalObservationBuilder,
)


def test_signal_observation_builder_matches_events_and_outcomes_by_timestamp() -> None:
    timestamp = pd.Timestamp("2024-01-01 10:00:00")

    events = [
        SignalEvent(
            timestamp=timestamp,
            signal_name="breakout",
            direction=1,
        )
    ]

    outcomes = [
        ForwardOutcome(
            timestamp=timestamp,
            value=0.01,
            horizon=5,
        )
    ]

    builder = SignalObservationBuilder()
    observations = builder.build(events=events, outcomes=outcomes)

    assert len(observations) == 1
    assert observations[0].event == events[0]
    assert observations[0].outcome == outcomes[0]


def test_signal_observation_builder_skips_event_without_outcome() -> None:
    events = [
        SignalEvent(
            timestamp=pd.Timestamp("2024-01-01 10:00:00"),
            signal_name="breakout",
            direction=1,
        )
    ]

    outcomes = [
        ForwardOutcome(
            timestamp=pd.Timestamp("2024-01-01 11:00:00"),
            value=0.01,
            horizon=5,
        )
    ]

    builder = SignalObservationBuilder()
    observations = builder.build(events=events, outcomes=outcomes)

    assert observations == []


def test_signal_observation_builder_returns_empty_list_for_empty_inputs() -> None:
    builder = SignalObservationBuilder()

    observations = builder.build(events=[], outcomes=[])

    assert observations == []


def test_signal_observation_builder_preserves_event_order() -> None:
    first_timestamp = pd.Timestamp("2024-01-01 10:00:00")
    second_timestamp = pd.Timestamp("2024-01-01 11:00:00")

    events = [
        SignalEvent(
            timestamp=first_timestamp,
            signal_name="breakout",
            direction=1,
        ),
        SignalEvent(
            timestamp=second_timestamp,
            signal_name="breakout",
            direction=-1,
        ),
    ]

    outcomes = [
        ForwardOutcome(
            timestamp=second_timestamp,
            value=-0.01,
            horizon=5,
        ),
        ForwardOutcome(
            timestamp=first_timestamp,
            value=0.02,
            horizon=5,
        ),
    ]

    builder = SignalObservationBuilder()
    observations = builder.build(events=events, outcomes=outcomes)

    assert len(observations) == 2
    assert observations[0].event.timestamp == first_timestamp
    assert observations[1].event.timestamp == second_timestamp
