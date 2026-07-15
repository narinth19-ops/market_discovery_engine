import duckdb
import pytest

import scripts.download_xauusd_history as runner


def test_database_guard_rejects_missing_price_bar_table():
    connection = duckdb.connect(":memory:")

    with pytest.raises(
        RuntimeError,
        match="price_bar table is missing",
    ):
        runner.ensure_database_ready(
            connection
        )


def test_database_guard_accepts_existing_price_bar_table():
    connection = duckdb.connect(":memory:")

    connection.execute(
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

    runner.ensure_database_ready(
        connection
    )
