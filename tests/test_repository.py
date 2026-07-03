import duckdb
import pandas as pd

from src.database.repository import MarketDataRepository


def create_test_db():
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

    return con


def test_repository_insert_and_load_bars():
    con = create_test_db()
    repo = MarketDataRepository(con)

    df = pd.DataFrame(
        {
            "symbol": ["XAUUSD", "XAUUSD"],
            "timeframe": ["1h", "1h"],
            "timestamp": pd.to_datetime(
                ["2024-01-01 00:00:00", "2024-01-01 01:00:00"],
                utc=True,
            ),
            "open": [100.0, 101.0],
            "high": [105.0, 106.0],
            "low": [99.0, 100.0],
            "close": [102.0, 103.0],
            "volume": [0.0, 0.0],
            "source": ["histdata", "histdata"],
        }
    )

    rows = repo.insert_bars(df)

    assert rows == 2

    result = repo.load_bars(
        symbol="XAUUSD",
        timeframe="1h",
        source="histdata",
    )

    assert len(result) == 2
    assert result.iloc[0]["symbol"] == "XAUUSD"


def test_repository_list_datasets():
    con = create_test_db()
    repo = MarketDataRepository(con)

    df = pd.DataFrame(
        {
            "symbol": ["XAUUSD"],
            "timeframe": ["1h"],
            "timestamp": pd.to_datetime(["2024-01-01 00:00:00"], utc=True),
            "open": [100.0],
            "high": [105.0],
            "low": [99.0],
            "close": [102.0],
            "volume": [0.0],
            "source": ["histdata"],
        }
    )

    repo.insert_bars(df)

    catalog = repo.list_datasets()

    assert len(catalog) == 1
    assert catalog.iloc[0]["symbol"] == "XAUUSD"
    assert catalog.iloc[0]["row_count"] == 1
