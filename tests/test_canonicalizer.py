from pathlib import Path

from src.datasource.histdata_reader import read_histdata
from src.pipeline.canonicalizer import canonicalize_histdata


CSV_PATH = Path(
    "data/unzipped/xauusd_2015/DAT_ASCII_XAUUSD_M1_2015.csv"
)


def test_canonicalize_histdata_columns():
    raw = read_histdata(CSV_PATH)

    df = canonicalize_histdata(
        raw,
        symbol="XAUUSD",
        timeframe="1min",
    )

    assert list(df.columns) == [
        "symbol",
        "timeframe",
        "timestamp",
        "open",
        "high",
        "low",
        "close",
        "volume",
        "source",
    ]


def test_canonicalize_histdata_values():
    raw = read_histdata(CSV_PATH)

    df = canonicalize_histdata(
        raw,
        symbol="XAUUSD",
        timeframe="1min",
    )

    row = df.iloc[0]

    assert row["symbol"] == "XAUUSD"
    assert row["timeframe"] == "1min"
    assert str(row["timestamp"]) == "2015-01-01 18:01:00+00:00"
    assert row["open"] == 1184.13
    assert row["high"] == 1184.44
    assert row["low"] == 1184.04
    assert row["close"] == 1184.13
    assert row["volume"] == 0
    assert row["source"] == "histdata"


def test_canonicalized_histdata_passes_validator():
    from src.pipeline.validator import validate_dataframe

    raw = read_histdata(CSV_PATH)

    df = canonicalize_histdata(
        raw,
        symbol="XAUUSD",
        timeframe="1min",
    )

    report = validate_dataframe(df)

    assert report.is_valid
    assert report.rows == 351666
