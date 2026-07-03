import pandas as pd

from src.research.session_effect import SessionEffectResearch


def test_session_effect_runs():
    df = pd.DataFrame(
        {
            "timestamp": pd.date_range(
                "2024-01-01",
                periods=24,
                freq="h",
            ),
            "return": [
                0.01, 0.02, -0.01, 0.00,
                0.01, -0.02, 0.03, 0.01,
                0.05, 0.04, 0.06, 0.03,
                0.04, 0.05, 0.04, 0.05,
                0.00, 0.01, -0.01, 0.02,
                0.01, 0.00, -0.02, 0.01,
            ],
        }
    )

    result = SessionEffectResearch().run(df)

    assert result.hypothesis == "session_effect"
    assert result.sample_size == 16
    assert isinstance(result.statistic, float)
    assert isinstance(result.p_value, float)
    assert isinstance(result.significant, bool)
    assert "cohen_d" in result.notes
