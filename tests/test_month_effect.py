import pandas as pd

from src.research.month_effect import MonthEffectResearch


def test_month_effect_runs():
    df = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2024-01-01",
                    "2024-01-02",
                    "2024-08-01",
                    "2024-08-02",
                ]
            ),
            "return": [
                0.01,
                0.02,
                -0.01,
                -0.02,
            ],
        }
    )

    result = MonthEffectResearch().run(df)

    assert result.hypothesis == "month_effect"
    assert result.sample_size == 4
    assert isinstance(result.statistic, float)
    assert isinstance(result.p_value, float)
    assert isinstance(result.significant, bool)
    assert "cohen_d" in result.notes
