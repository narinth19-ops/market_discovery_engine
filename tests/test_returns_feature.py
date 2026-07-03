import pandas as pd

from src.features.returns import add_returns


def test_add_returns_columns():
    df = pd.DataFrame(
        {
            "close": [100.0, 105.0, 110.0],
        }
    )

    out = add_returns(df)

    assert "return" in out.columns
    assert "log_return" in out.columns


def test_add_returns_values():
    df = pd.DataFrame(
        {
            "close": [100.0, 105.0],
        }
    )

    out = add_returns(df)

    assert pd.isna(out.iloc[0]["return"])
    assert round(out.iloc[1]["return"], 4) == 0.05
