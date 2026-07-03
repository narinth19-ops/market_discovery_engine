import pandas as pd

from src.features.true_range import add_true_range


def test_true_range_column():

    df = pd.DataFrame(
        {
            "high": [110, 112],
            "low": [100, 101],
            "close": [105, 110],
        }
    )

    out = add_true_range(df)

    assert "true_range" in out.columns


def test_true_range_value():

    df = pd.DataFrame(
        {
            "high": [110, 112],
            "low": [100, 101],
            "close": [105, 110],
        }
    )

    out = add_true_range(df)

    assert out.iloc[0]["true_range"] == 10
