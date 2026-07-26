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
            symbol TEXT NOT NULL,
            timeframe TEXT NOT NULL,
            timestamp TIMESTAMP NOT NULL,
            open DOUBLE NOT NULL,
            high DOUBLE NOT NULL,
            low DOUBLE NOT NULL,
            close DOUBLE NOT NULL,
            volume DOUBLE,
            source TEXT NOT NULL,
            ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    assert "ingested_at" not in df.columns

    rows = insert_price_bars(con, df)

    assert rows == len(df)

    count = con.sql(
        "SELECT COUNT(*) FROM price_bar"
    ).fetchone()[0]

    assert count == len(df)

    ingested_count = con.sql(
        """
        SELECT COUNT(*)
        FROM price_bar
        WHERE ingested_at IS NOT NULL
        """
    ).fetchone()[0]

    assert ingested_count == len(df)
