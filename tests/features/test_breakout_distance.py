import pandas as pd

from src.features.breakout_distance import add_breakout_distance


def test_add_breakout_distance_adds_distance_in_atr_units():
    df = pd.DataFrame(
        {
            "high": [10.0, 11.0, 12.0],
            "close": [10.0, 12.0, 13.0],
            "atr_14": [2.0, 2.0, 2.0],
        }
    )

    result = add_breakout_distance(df)

    assert "breakout_distance_atr" in result.columns
    assert pd.isna(result["breakout_distance_atr"].iloc[0])
    assert result["breakout_distance_atr"].iloc[1] == 1.0
    assert result["breakout_distance_atr"].iloc[2] == 1.0


def test_add_breakout_distance_requires_columns():
    df = pd.DataFrame({"close": [1.0]})

    try:
        add_breakout_distance(df)
    except ValueError as error:
        assert "Missing required columns" in str(error)
    else:
        raise AssertionError("Expected ValueError")
