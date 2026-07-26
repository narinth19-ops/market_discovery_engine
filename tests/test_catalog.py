from datetime import datetime

import duckdb
import pandas as pd

from src.database.catalog import update_dataset_catalog


def test_update_dataset_catalog():
    con = duckdb.connect(":memory:")
    con.execute(
        "SET TimeZone = 'Asia/Bangkok'"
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

    update_dataset_catalog(con, df)

    result = con.sql(
        """
        SELECT
            symbol,
            timeframe,
            source,
            first_bar,
            last_bar,
            row_count
        FROM dataset
        """
    ).fetchone()

    assert result == (
        "XAUUSD",
        "1h",
        "histdata",
        datetime(
            2024,
            1,
            1,
            0,
            0,
        ),
        datetime(
            2024,
            1,
            1,
            1,
            0,
        ),
        2,
    )
