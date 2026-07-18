import pandas as pd

from src.research.signals.breakout import BreakoutSignalGenerator


def test_breakout_generates_signal():

    df = pd.DataFrame(
        {
            "high": [100, 101, 102],
            "close": [99, 102, 101],
        },
        index=pd.to_datetime(
            [
                "2024-01-01",
                "2024-01-02",
                "2024-01-03",
            ]
        ),
    )

    generator = BreakoutSignalGenerator()

    events = generator.generate(df)

    assert len(events) == 1

    assert events[0].signal_name == "breakout"

    assert events[0].direction == 1


def test_breakout_signal_generator_preserves_liquidity_features_in_event_metadata() -> None:
    data = pd.DataFrame(
        {
            "high": [
                100.0,
                101.0,
                102.0,
            ],
            "close": [
                99.0,
                100.5,
                101.5,
            ],
            "previous_day_high_rejection": [
                False,
                True,
                False,
            ],
            "previous_day_low_rejection": [
                False,
                False,
                True,
            ],
            "previous_day_high_sweep_distance": [
                0.0,
                1.25,
                0.0,
            ],
            "previous_day_low_sweep_distance": [
                0.0,
                0.0,
                1.5,
            ],
            "previous_day_high_recovery_distance": [
                0.0,
                0.75,
                0.0,
            ],
            "previous_day_low_recovery_distance": [
                0.0,
                0.0,
                0.8,
            ],
        },
        index=pd.to_datetime(
            [
                "2024-01-01 09:00:00",
                "2024-01-01 10:00:00",
                "2024-01-01 11:00:00",
            ]
        ),
    )

    events = BreakoutSignalGenerator().generate(data)

    assert len(events) == 2

    first_metadata = events[0].metadata
    second_metadata = events[1].metadata

    assert first_metadata is not None
    assert second_metadata is not None

    assert first_metadata["previous_day_high_rejection"] is True
    assert first_metadata["previous_day_low_rejection"] is False
    assert first_metadata["previous_day_high_sweep_distance"] == 1.25
    assert first_metadata["previous_day_low_sweep_distance"] == 0.0
    assert first_metadata["previous_day_high_recovery_distance"] == 0.75
    assert first_metadata["previous_day_low_recovery_distance"] == 0.0

    assert second_metadata["previous_day_high_rejection"] is False
    assert second_metadata["previous_day_low_rejection"] is True
    assert second_metadata["previous_day_high_sweep_distance"] == 0.0
    assert second_metadata["previous_day_low_sweep_distance"] == 1.5
    assert second_metadata["previous_day_high_recovery_distance"] == 0.0
    assert second_metadata["previous_day_low_recovery_distance"] == 0.8


def test_breakout_signal_generator_preserves_liquidity_distance_buckets_in_event_metadata() -> None:
    data = pd.DataFrame(
        {
            "high": [
                100.0,
                101.0,
                102.0,
            ],
            "close": [
                99.0,
                100.5,
                101.5,
            ],
            "previous_day_high_sweep_distance_bucket": [
                "none",
                "Q2",
                "Q1",
            ],
            "previous_day_low_sweep_distance_bucket": [
                "none",
                "Q1",
                "Q3",
            ],
            "previous_day_high_recovery_distance_bucket": [
                "none",
                "Q3",
                "Q1",
            ],
            "previous_day_low_recovery_distance_bucket": [
                "none",
                "Q1",
                "Q4",
            ],
        },
        index=pd.to_datetime(
            [
                "2024-01-01 09:00:00",
                "2024-01-01 10:00:00",
                "2024-01-01 11:00:00",
            ]
        ),
    )

    events = BreakoutSignalGenerator().generate(data)

    assert len(events) == 2

    first_metadata = events[0].metadata
    second_metadata = events[1].metadata

    assert first_metadata is not None
    assert second_metadata is not None

    assert (
        first_metadata[
            "previous_day_high_sweep_distance_bucket"
        ]
        == "Q2"
    )
    assert (
        first_metadata[
            "previous_day_low_sweep_distance_bucket"
        ]
        == "Q1"
    )
    assert (
        first_metadata[
            "previous_day_high_recovery_distance_bucket"
        ]
        == "Q3"
    )
    assert (
        first_metadata[
            "previous_day_low_recovery_distance_bucket"
        ]
        == "Q1"
    )

    assert (
        second_metadata[
            "previous_day_high_sweep_distance_bucket"
        ]
        == "Q1"
    )
    assert (
        second_metadata[
            "previous_day_low_sweep_distance_bucket"
        ]
        == "Q3"
    )
    assert (
        second_metadata[
            "previous_day_high_recovery_distance_bucket"
        ]
        == "Q1"
    )
    assert (
        second_metadata[
            "previous_day_low_recovery_distance_bucket"
        ]
        == "Q4"
    )


def test_breakout_signal_generator_preserves_range_compression_ratio_in_event_metadata() -> None:
    data = pd.DataFrame(
        {
            "high": [
                100.0,
                101.0,
                102.0,
            ],
            "close": [
                99.0,
                102.0,
                101.0,
            ],
            "range_compression_ratio_20": [
                0.8,
                1.2,
                2.0,
            ],
        },
        index=pd.to_datetime(
            [
                "2024-01-01 09:00:00",
                "2024-01-01 10:00:00",
                "2024-01-01 11:00:00",
            ]
        ),
    )

    events = BreakoutSignalGenerator().generate(data)

    assert len(events) == 1

    metadata = events[0].metadata

    assert metadata is not None
    assert metadata["range_compression_ratio_20"] == 1.2


def test_breakout_signal_generator_preserves_parkinson_volatility_in_event_metadata() -> None:
    data = pd.DataFrame(
        {
            "high": [
                100.0,
                101.0,
                102.0,
            ],
            "close": [
                99.0,
                102.0,
                101.0,
            ],
            "parkinson_volatility_20": [
                0.75,
                0.80,
                0.95,
            ],
        },
        index=pd.to_datetime(
            [
                "2024-01-01 09:00:00",
                "2024-01-01 10:00:00",
                "2024-01-01 11:00:00",
            ]
        ),
    )

    events = BreakoutSignalGenerator().generate(data)

    assert len(events) == 1

    metadata = events[0].metadata

    assert metadata is not None
    assert metadata["parkinson_volatility_20"] == 0.80
