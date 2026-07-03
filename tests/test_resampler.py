from pathlib import Path

from src.datasource.histdata_reader import read_histdata
from src.pipeline.canonicalizer import canonicalize_histdata
from src.pipeline.resampler import resample_ohlc


CSV_PATH = Path(
    "data/unzipped/xauusd_2015/DAT_ASCII_XAUUSD_M1_2015.csv"
)


def test_resample_to_5m():

    raw = read_histdata(CSV_PATH)

    df = canonicalize_histdata(
        raw,
        symbol="XAUUSD",
        timeframe="1min",
    )

    out = resample_ohlc(df, "5min")

    assert len(out) < len(df)

    assert out.iloc[0]["timeframe"] == "5min"

    assert out.iloc[0]["symbol"] == "XAUUSD"


def test_resample_to_1h():

    raw = read_histdata(CSV_PATH)

    df = canonicalize_histdata(
        raw,
        symbol="XAUUSD",
        timeframe="1min",
    )

    out = resample_ohlc(df, "1h")

    assert out.iloc[0]["timeframe"] == "1h"

    assert out.iloc[0]["symbol"] == "XAUUSD"


def test_resample_to_daily():

    raw = read_histdata(CSV_PATH)

    df = canonicalize_histdata(
        raw,
        symbol="XAUUSD",
        timeframe="1min",
    )

    out = resample_ohlc(df, "1d")

    assert out.iloc[0]["timeframe"] == "1d"

    assert out.iloc[0]["symbol"] == "XAUUSD"
