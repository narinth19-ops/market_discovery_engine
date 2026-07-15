import duckdb

from src.datasource.validation.analyzer import (
    DatasetCoverageAnalyzer,
)


def test_analyzer_reports_missing_intervals():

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
            '2026-01-01 02:00:00',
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

    assert len(
        report.missing_intervals
    ) == 1
