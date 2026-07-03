import duckdb

from pathlib import Path

from src.pipeline.load_histdata import load_histdata


CSV_PATH = Path(
    "data/unzipped/xauusd_2015/DAT_ASCII_XAUUSD_M1_2015.csv"
)


def test_full_pipeline():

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

    rows = load_histdata(
        con,
        CSV_PATH,
        symbol="XAUUSD",
    )

    assert rows > 0

    total = con.sql(
        "SELECT COUNT(*) FROM price_bar"
    ).fetchone()[0]

    assert total == rows

    timeframes = con.sql(
        """
        SELECT DISTINCT timeframe
        FROM price_bar
        ORDER BY timeframe
        """
    ).fetchall()

    tf = [x[0] for x in timeframes]

    assert tf == [
        "15min",
        "1d",
        "1h",
        "1min",
        "30min",
        "4h",
        "5min",
    ]
