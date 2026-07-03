import duckdb

from pathlib import Path

from src.datasource.histdata_reader import read_histdata
from src.pipeline.canonicalizer import canonicalize_histdata
from src.pipeline.resampler import resample_ohlc
from src.database.loader import insert_price_bars


CSV_PATH = Path(
    "data/unzipped/xauusd_2015/DAT_ASCII_XAUUSD_M1_2015.csv"
)


def test_insert_into_duckdb():

    raw = read_histdata(CSV_PATH)

    df = canonicalize_histdata(
        raw,
        symbol="XAUUSD",
        timeframe="1min",
    )

    df = resample_ohlc(df, "1h")

    con = duckdb.connect(":memory:")

    con.execute(
        """
        CREATE TABLE price_bar(
            symbol TEXT,
            timeframe TEXT,
            timestamp TIMESTAMP,
            open DOUBLE,
            high DOUBLE,
            low DOUBLE,
            close DOUBLE,
            volume DOUBLE,
            source TEXT
        )
        """
    )

    rows = insert_price_bars(con, df)

    assert rows == len(df)

    count = con.sql(
        "SELECT COUNT(*) FROM price_bar"
    ).fetchone()[0]

    assert count == len(df)
