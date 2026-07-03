from __future__ import annotations

from src.research.result import ResearchResult


def test_research_result_supports_optional_edge_metrics():
    result = ResearchResult(
        hypothesis="breakout_signal",
        sample_size=100,
        statistic=2.1,
        p_value=0.03,
        significant=True,
        notes="test",
        mean=0.001,
        median=0.0005,
        std=0.01,
        win_rate=0.56,
    )

    assert result.mean == 0.001
    assert result.median == 0.0005
    assert result.std == 0.01
    assert result.win_rate == 0.56


def test_research_result_keeps_metrics_optional():
    result = ResearchResult(
        hypothesis="session_effect",
        sample_size=10,
        statistic=1.0,
        p_value=0.1,
        significant=False,
    )

    assert result.mean is None
    assert result.median is None
    assert result.std is None
    assert result.win_rate is None
