import pandas as pd

from src.research.result import ResearchResult
from src.research.volatility_effect import VolatilityEffect


def test_volatility_effect_returns_research_result():
    df = pd.DataFrame(
        {
            "timestamp": pd.date_range(
                "2024-01-01",
                periods=100,
                freq="h",
            ),
            "atr": [1.0] * 50 + [3.0] * 50,
            "return": [0.001] * 50 + [0.01] * 50,
        }
    )

    research = VolatilityEffect()
    result = research.run(df)

    assert isinstance(result, ResearchResult)
    assert result.hypothesis == "volatility_effect"
    assert result.sample_size == 99
    assert isinstance(result.statistic, float)
    assert isinstance(result.p_value, float)
    assert isinstance(result.significant, bool)


def test_volatility_effect_requires_atr_column():
    df = pd.DataFrame(
        {
            "return": [0.01, 0.02, 0.03],
        }
    )

    research = VolatilityEffect()

    try:
        research.run(df)
    except ValueError as error:
        assert "atr" in str(error)
    else:
        raise AssertionError("Expected ValueError")


def test_volatility_effect_requires_return_column():
    df = pd.DataFrame(
        {
            "atr": [1.0, 2.0, 3.0],
        }
    )

    research = VolatilityEffect()

    try:
        research.run(df)
    except ValueError as error:
        assert "return" in str(error)
    else:
        raise AssertionError("Expected ValueError")
