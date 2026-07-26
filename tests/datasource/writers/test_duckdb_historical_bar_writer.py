from datetime import datetime, timezone

import duckdb
import pytest

from src.datasource.providers.market_bar import MarketBar
from src.datasource.writers.duckdb_writer import DuckDBHistoricalBarWriter


@pytest.mark.parametrize(
    "duckdb_timezone",
    [
        "UTC",
        "Asia/Bangkok",
    ],
)
def test_duckdb_historical_bar_writer_inserts_canonical_market_bar(
    duckdb_timezone,
):
    connection = duckdb.connect(":memory:")
    connection.execute(
        "SET TimeZone = ?",
        [
            duckdb_timezone,
        ],
    )

    connection.execute(
        """
        CREATE TABLE price_bar (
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

    writer = DuckDBHistoricalBarWriter(connection)

    writer.write_bars(
        [
            MarketBar(
                timestamp=datetime(
                    2026,
                    1,
                    2,
                    3,
                    4,
                    5,
                    tzinfo=timezone.utc,
                ),
                open=2640.10,
                high=2645.20,
                low=2638.30,
                close=2643.40,
                volume=None,
                provider="twelve_data",
                symbol="XAUUSD",
                interval="1min",
            )
        ]
    )

    row = connection.execute(
        """
        SELECT
            symbol,
            timeframe,
            timestamp,
            open,
            high,
            low,
            close,
            volume,
            source,
            ingested_at
        FROM price_bar
        """
    ).fetchone()

    assert row is not None
    assert row[0] == "XAUUSD"
    assert row[1] == "1min"
    assert row[2] == datetime(2026, 1, 2, 3, 4, 5)
    assert row[3] == 2640.10
    assert row[4] == 2645.20
    assert row[5] == 2638.30
    assert row[6] == 2643.40
    assert row[7] is None
    assert row[8] == "twelve_data"
    assert row[9] is not None
