from pathlib import Path

import pandas as pd

from src.datasource.histdata_reader import read_histdata


CSV_PATH = Path(
    "data/unzipped/xauusd_2015/DAT_ASCII_XAUUSD_M1_2015.csv"
)


def test_read_histdata_returns_dataframe():
    df = read_histdata(CSV_PATH)

    assert isinstance(df, pd.DataFrame)
    assert len(df) == 351666
    assert list(df.columns) == [
        "datetime",
        "open",
        "high",
        "low",
        "close",
        "volume",
    ]


def test_read_histdata_first_row():
    df = read_histdata(CSV_PATH)

    row = df.iloc[0]

    assert row["datetime"] == "20150101 180100"
    assert row["open"] == 1184.13
    assert row["high"] == 1184.44
    assert row["low"] == 1184.04
    assert row["close"] == 1184.13
    assert row["volume"] == 0
