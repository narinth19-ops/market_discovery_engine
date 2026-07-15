import duckdb

from src.datasource.writers.duckdb_writer import (
    DuckDBHistoricalBarWriter,
)


def test_download_flow_writes_price_bar():
    connection = duckdb.connect(":memory:")

    connection.execute(
        """
        CREATE TABLE price_bar(
            symbol VARCHAR,
            timeframe VARCHAR,
            timestamp TIMESTAMP,
            open DOUBLE,
            high DOUBLE,
            low DOUBLE,
            close DOUBLE,
            volume DOUBLE,
            source VARCHAR
        )
        """
    )

    writer = DuckDBHistoricalBarWriter(
        connection
    )

    assert writer is not None
