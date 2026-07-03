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

    con.execute(
        """
        CREATE TABLE dataset (
            dataset_id INTEGER PRIMARY KEY,
            symbol TEXT NOT NULL,
            timeframe TEXT NOT NULL,
            source TEXT NOT NULL,
            timezone TEXT NOT NULL,
            first_bar TIMESTAMP,
            last_bar TIMESTAMP,
            row_count BIGINT DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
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

    catalog_rows = con.sql(
        "SELECT COUNT(*) FROM dataset"
    ).fetchone()[0]

    assert catalog_rows == 7
