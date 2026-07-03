from __future__ import annotations

import pandas as pd

from src.research.signals.breakout_research import BreakoutSignalResearch


def test_breakout_signal_research_returns_result_with_metrics():
    data = pd.DataFrame(
        {
            "high": [100.0, 101.0, 102.0, 103.0],
            "close": [99.0, 102.0, 101.0, 104.0],
        },
        index=pd.to_datetime(
            [
                "2024-01-01",
                "2024-01-02",
                "2024-01-03",
                "2024-01-04",
            ]
        ),
    )

    research = BreakoutSignalResearch(horizon=1)
    result = research.run(data)

    assert result.hypothesis == "breakout_signal_h1"
    assert result.sample_size == 1
    assert result.mean is not None
    assert result.median is not None
    assert result.std is not None
    assert result.win_rate is not None
    assert result.p_value == 1.0
    assert result.significant is False


def test_breakout_signal_research_handles_no_signals():
    data = pd.DataFrame(
        {
            "high": [100.0, 101.0, 102.0],
            "close": [99.0, 100.0, 101.0],
        },
        index=pd.to_datetime(
            [
                "2024-01-01",
                "2024-01-02",
                "2024-01-03",
            ]
        ),
    )

    research = BreakoutSignalResearch(horizon=1)
    result = research.run(data)

    assert result.sample_size == 0
    assert result.mean is None
    assert result.win_rate is None
    assert result.p_value == 1.0
    assert result.significant is False


def test_breakout_signal_research_runs_one_sample_ttest():
    data = pd.DataFrame(
        {
            "high": [
                100.0,
                101.0,
                102.0,
                103.0,
                104.0,
                105.0,
                106.0,
            ],
            "close": [
                99.0,
                102.0,
                103.0,
                104.0,
                105.0,
                106.0,
                107.0,
            ],
        },
        index=pd.date_range("2024-01-01", periods=7, freq="D"),
    )

    research = BreakoutSignalResearch(horizon=1)
    result = research.run(data)

    assert result.sample_size > 1
    assert result.statistic != 0.0
    assert result.p_value < 1.0
    assert result.mean > 0.0
    assert result.notes == "One-sample t-test: breakout forward return mean > 0."
