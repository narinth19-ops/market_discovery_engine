import pandas as pd

from src.research.weekday_effect import WeekdayEffectResearch


def test_weekday_effect_runs():
    df = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2024-01-01",
                    "2024-01-01",
                    "2024-01-05",
                    "2024-01-05",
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

    result = WeekdayEffectResearch().run(df)

    assert result.hypothesis == "weekday_effect"
    assert result.sample_size == 4
    assert isinstance(result.statistic, float)
    assert isinstance(result.p_value, float)
    assert isinstance(result.significant, bool)
    assert "cohen_d" in result.notes
