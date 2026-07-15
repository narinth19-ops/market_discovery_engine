import duckdb


def test_price_bar_validation_query():

    connection = duckdb.connect(":memory:")

    connection.execute(
        """
        CREATE TABLE price_bar(
            symbol VARCHAR,
            timeframe VARCHAR,
            timestamp TIMESTAMP,
            close DOUBLE
        )
        """
    )

    connection.execute(
        """
        INSERT INTO price_bar VALUES
        (
            'XAUUSD',
            '1h',
            '2026-01-01 00:00:00',
            4300
        )
        """
    )

    count = connection.sql(
        """
        SELECT COUNT(*)
        FROM price_bar
        WHERE symbol='XAUUSD'
        """
    ).fetchone()[0]

    assert count == 1
