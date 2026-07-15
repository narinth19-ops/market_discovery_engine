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



def test_analyzer_classifies_expected_and_unexpected_gaps():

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
            '2026-01-03 12:00:00',
            'twelve_data'
        ),
        (
            'XAUUSD',
            '1h',
            '2026-01-04 13:00:00',
            'twelve_data'
        ),
        (
            'XAUUSD',
            '1h',
            '2026-01-05 09:00:00',
            'twelve_data'
        ),
        (
            'XAUUSD',
            '1h',
            '2026-01-05 11:00:00',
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

    assert report.total_missing_intervals == 44
    assert report.expected_market_gaps == 24
    assert report.unexpected_gaps == 20
    assert len(report.gap_classifications) == 3
