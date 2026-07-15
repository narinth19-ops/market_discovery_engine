import duckdb

from scripts.run_dataset_coverage_report import (
    build_report,
)

from src.datasource.validation.analyzer import (
    DatasetCoverageAnalyzer,
)


def test_build_report_from_duckdb():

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
        )
        """
    )

    analyzer = DatasetCoverageAnalyzer(
        connection
    )

    report = build_report(
        analyzer=analyzer,
        symbol="XAUUSD",
        timeframe="1h",
        source="twelve_data",
    )

    assert report.symbol == "XAUUSD"
    assert report.row_count == 1
