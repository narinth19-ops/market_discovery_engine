import pandas as pd

from src.research.signals import (
    ForwardOutcome,
    SignalEvent,
    SignalObservation,
    SignalObservationDataset,
)


def test_signal_observation_dataset_converts_observations_to_frame() -> None:
    timestamp = pd.Timestamp("2024-01-01 10:00:00")

    observation = SignalObservation(
        event=SignalEvent(
            timestamp=timestamp,
            signal_name="breakout",
            direction=1,
            metadata={"level": 2050.0},
        ),
        outcome=ForwardOutcome(
            timestamp=timestamp,
            value=0.015,
            horizon=5,
            metadata={"unit": "return"},
        ),
    )

    dataset = SignalObservationDataset(observations=[observation])
    frame = dataset.to_frame()

    assert list(frame.columns) == [
        "timestamp",
        "signal_name",
        "direction",
        "outcome_value",
        "horizon",
        "event_metadata",
        "outcome_metadata",
    ]

    assert len(frame) == 1
    assert frame.loc[0, "timestamp"] == timestamp
    assert frame.loc[0, "signal_name"] == "breakout"
    assert frame.loc[0, "direction"] == 1
    assert frame.loc[0, "outcome_value"] == 0.015
    assert frame.loc[0, "horizon"] == 5
    assert frame.loc[0, "event_metadata"] == {"level": 2050.0}
    assert frame.loc[0, "outcome_metadata"] == {"unit": "return"}


def test_signal_observation_dataset_handles_empty_observations() -> None:
    dataset = SignalObservationDataset(observations=[])

    frame = dataset.to_frame()

    assert frame.empty
