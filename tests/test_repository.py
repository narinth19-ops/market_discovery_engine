from datetime import datetime

import duckdb
import pandas as pd

from src.database.repository import MarketDataRepository


def create_test_db():
    con = duckdb.connect(":memory:")

    con.execute("""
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
    """)

    con.execute("""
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
    """)

    return con


def sample_bars():
    return pd.DataFrame(
        {
            "symbol": ["XAUUSD", "XAUUSD", "EURUSD"],
            "timeframe": ["1h", "1h", "1h"],
            "timestamp": pd.to_datetime(
                [
                    "2024-01-01 00:00:00",
                    "2024-01-01 01:00:00",
                    "2024-01-01 00:00:00",
                ],
                utc=True,
            ),
            "open": [100.0, 101.0, 1.10],
            "high": [105.0, 106.0, 1.12],
            "low": [99.0, 100.0, 1.09],
            "close": [102.0, 103.0, 1.11],
            "volume": [0.0, 0.0, 0.0],
            "source": ["histdata", "histdata", "histdata"],
        }
    )


def test_repository_insert_and_load_bars():
    con = create_test_db()
    repo = MarketDataRepository(con)

    repo.insert_bars(sample_bars())

    result = repo.load_bars(
        symbol="XAUUSD",
        timeframe="1h",
        source="histdata",
    )

    assert len(result) == 2
    assert result.iloc[0]["symbol"] == "XAUUSD"


def test_repository_load_bars_date_filter():
    con = create_test_db()
    con.execute(
        "SET TimeZone = 'Asia/Bangkok'"
    )
    repo = MarketDataRepository(con)

    repo.insert_bars(sample_bars())

    stored_timestamps = con.execute(
        """
        SELECT timestamp
        FROM price_bar
        WHERE symbol = 'XAUUSD'
        ORDER BY timestamp
        """
    ).fetchall()

    assert stored_timestamps[0][0] == datetime(
        2024,
        1,
        1,
        0,
        0,
    )

    result = repo.load_bars(
        symbol="XAUUSD",
        timeframe="1h",
        start="2024-01-01 01:00:00",
    )

    assert len(result) == 1
    assert result.iloc[0]["close"] == 103.0


def test_repository_list_datasets():
    con = create_test_db()
    con.execute(
        "SET TimeZone = 'Asia/Bangkok'"
    )
    repo = MarketDataRepository(con)

    repo.insert_bars(sample_bars())

    catalog = repo.list_datasets()
    summary = repo.dataset_summary()

    assert len(catalog) == 2

    catalog_xauusd = catalog.loc[
        catalog["symbol"].eq("XAUUSD")
    ].iloc[0]
    summary_xauusd = summary.loc[
        summary["symbol"].eq("XAUUSD")
    ].iloc[0]

    assert catalog_xauusd["first_bar"] == (
        summary_xauusd["first_bar"]
    )
    assert catalog_xauusd["last_bar"] == (
        summary_xauusd["last_bar"]
    )
    assert catalog_xauusd["first_bar"] == datetime(
        2024,
        1,
        1,
        0,
        0,
    )
    assert catalog_xauusd["last_bar"] == datetime(
        2024,
        1,
        1,
        1,
        0,
    )


def test_repository_list_symbols():
    con = create_test_db()
    repo = MarketDataRepository(con)

    repo.insert_bars(sample_bars())

    assert repo.list_symbols() == ["EURUSD", "XAUUSD"]


def test_repository_list_timeframes():
    con = create_test_db()
    repo = MarketDataRepository(con)

    repo.insert_bars(sample_bars())

    assert repo.list_timeframes("XAUUSD") == ["1h"]


def test_repository_dataset_summary():
    con = create_test_db()
    repo = MarketDataRepository(con)

    repo.insert_bars(sample_bars())

    summary = repo.dataset_summary()

    assert len(summary) == 2
    assert "rows" in summary.columns
