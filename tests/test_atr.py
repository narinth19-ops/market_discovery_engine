import pandas as pd

from src.features.atr import add_atr


def sample_df():

    return pd.DataFrame(
        {
            "high": [11,12,13,14,15,16],
            "low": [9,10,11,12,13,14],
            "close": [10,11,12,13,14,15],
        }
    )


def test_atr_column():

    out = add_atr(sample_df(), period=3)

    assert "atr_3" in out.columns


def test_atr_has_nan():

    out = add_atr(sample_df(), period=3)

    assert pd.isna(out.iloc[0]["atr_3"])


def test_atr_last_value():

    out = add_atr(sample_df(), period=3)

    assert out.iloc[-1]["atr_3"] > 0
