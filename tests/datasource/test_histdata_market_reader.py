from pathlib import Path

import pandas as pd

from src.datasource.histdata_market_reader import (
    read_histdata_market_frame,
)


CSV_PATH = Path(
    "data/unzipped/xauusd_2015/DAT_ASCII_XAUUSD_M1_2015.csv"
)


def test_read_histdata_market_frame_returns_dataframe():
    df = read_histdata_market_frame(
        CSV_PATH
    )

    assert isinstance(df, pd.DataFrame)


def test_read_histdata_market_frame_uses_timestamp_index():
    df = read_histdata_market_frame(
        CSV_PATH
    )

    assert df.index.name == "timestamp"
    assert isinstance(
        df.index,
        pd.DatetimeIndex,
    )


def test_read_histdata_market_frame_returns_market_columns():
    df = read_histdata_market_frame(
        CSV_PATH
    )

    assert list(df.columns) == [
        "open",
        "high",
        "low",
        "close",
        "volume",
    ]


def test_read_histdata_market_frame_preserves_first_row():
    df = read_histdata_market_frame(
        CSV_PATH
    )

    row = df.iloc[0]

    assert row["open"] == 1184.13
    assert row["high"] == 1184.44
    assert row["low"] == 1184.04
    assert row["close"] == 1184.13
    assert row["volume"] == 0
