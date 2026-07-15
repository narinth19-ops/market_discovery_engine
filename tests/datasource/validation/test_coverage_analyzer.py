import duckdb

from src.datasource.validation.analyzer import (
    DatasetCoverageAnalyzer,
)


def test_analyzer_reads_price_bar_metrics():

    connection = duckdb.connect(
        ":memory:"
    )

    connection.execute(
        """
        CREATE TABLE price_bar(
            symbol TEXT,
            timeframe TEXT,
            timestamp TIMESTAMP,
            source TEXT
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
            'twelve_data'
        ),
        (
            'XAUUSD',
            '1h',
            '2026-01-01 01:00:00',
            'twelve_data'
        )
        """
    )

    analyzer = DatasetCoverageAnalyzer(
        connection
    )

    report = analyzer.analyze(
        symbol="XAUUSD",
        timeframe="1h",
        source="twelve_data",
    )

    assert report.row_count == 2
    assert report.symbol == "XAUUSD"
    assert report.timeframe == "1h"
