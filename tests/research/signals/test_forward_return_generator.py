from __future__ import annotations

import pandas as pd
import pytest

from src.research.signals.forward_return import ForwardReturnOutcomeGenerator
from src.research.signals.models import SignalEvent


def make_event(timestamp: pd.Timestamp) -> SignalEvent:
    return SignalEvent(
        timestamp=timestamp,
        signal_name="test_signal",
        direction=1,
        metadata=None,
    )


def test_forward_return_calculates_correct_value():
    data = pd.DataFrame(
        {"close": [100.0, 101.0, 103.0, 102.0, 105.0]},
        index=pd.to_datetime(
            [
                "2024-01-01",
                "2024-01-02",
                "2024-01-03",
                "2024-01-04",
                "2024-01-05",
            ]
        ),
    )

    generator = ForwardReturnOutcomeGenerator(horizon=2)
    outcomes = generator.generate(
        data,
        [make_event(data.index[0])],
    )

    assert len(outcomes) == 1
    assert outcomes[0].timestamp == data.index[0]
    assert outcomes[0].horizon == 2
    assert outcomes[0].value == pytest.approx(0.03)


def test_forward_return_handles_multiple_signals():
    data = pd.DataFrame(
        {"close": [100.0, 101.0, 103.0, 102.0, 105.0]},
        index=pd.to_datetime(
            [
                "2024-01-01",
                "2024-01-02",
                "2024-01-03",
                "2024-01-04",
                "2024-01-05",
            ]
        ),
    )

    generator = ForwardReturnOutcomeGenerator(horizon=1)
    outcomes = generator.generate(
        data,
        [
            make_event(data.index[0]),
            make_event(data.index[2]),
        ],
    )

    assert len(outcomes) == 2
    assert outcomes[0].value == pytest.approx(0.01)
    assert outcomes[1].value == pytest.approx((102.0 - 103.0) / 103.0)


def test_forward_return_skips_event_when_horizon_exceeds_data():
    data = pd.DataFrame(
        {"close": [100.0, 101.0, 103.0]},
        index=pd.to_datetime(
            [
                "2024-01-01",
                "2024-01-02",
                "2024-01-03",
            ]
        ),
    )

    generator = ForwardReturnOutcomeGenerator(horizon=2)
    outcomes = generator.generate(
        data,
        [make_event(data.index[2])],
    )

    assert outcomes == []


def test_forward_return_returns_empty_when_no_events():
    data = pd.DataFrame(
        {"close": [100.0, 101.0, 103.0]},
        index=pd.to_datetime(
            [
                "2024-01-01",
                "2024-01-02",
                "2024-01-03",
            ]
        ),
    )

    generator = ForwardReturnOutcomeGenerator(horizon=1)

    assert generator.generate(data, []) == []


def test_forward_return_requires_positive_horizon():
    with pytest.raises(ValueError, match="horizon must be positive"):
        ForwardReturnOutcomeGenerator(horizon=0)


def test_forward_return_requires_close_column():
    data = pd.DataFrame(
        {"open": [100.0, 101.0]},
        index=pd.to_datetime(["2024-01-01", "2024-01-02"]),
    )

    generator = ForwardReturnOutcomeGenerator(horizon=1)

    with pytest.raises(ValueError, match="close column is required"):
        generator.generate(data, [make_event(data.index[0])])
