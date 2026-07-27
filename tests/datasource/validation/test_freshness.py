from datetime import datetime, timedelta, timezone

import duckdb
import pytest

from src.datasource.validation.freshness import (
    DatasetFreshnessAnalyzer,
)


def _build_connection():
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

    return connection


def test_analyzer_marks_recent_dataset_as_fresh() -> None:
    connection = _build_connection()

    connection.execute(
        """
        INSERT INTO price_bar VALUES
        (
            'XAUUSD',
            '1h',
            '2026-07-14 23:00:00',
            'twelve_data'
        )
        """
    )

    analyzer = DatasetFreshnessAnalyzer(
        connection
    )

    report = analyzer.analyze(
        symbol="XAUUSD",
        timeframe="1h",
        source="twelve_data",
        reference_time=datetime(
            2026,
            7,
            15,
            0,
            5,
            tzinfo=timezone.utc,
        ),
        maximum_allowed_lag=timedelta(
            hours=2
        ),
    )

    assert report.latest_timestamp == datetime(
        2026,
        7,
        14,
        23,
        0,
    )
    assert report.lag == timedelta(
        hours=1,
        minutes=5,
    )
    assert report.is_fresh is True


def test_analyzer_normalizes_non_utc_reference_time() -> None:
    connection = _build_connection()

    connection.execute(
        """
        INSERT INTO price_bar VALUES
        (
            'XAUUSD',
            '1h',
            '2026-07-14 23:00:00',
            'twelve_data'
        )
        """
    )

    analyzer = DatasetFreshnessAnalyzer(
        connection
    )

    report = analyzer.analyze(
        symbol="XAUUSD",
        timeframe="1h",
        source="twelve_data",
        reference_time=datetime(
            2026,
            7,
            15,
            7,
            5,
            tzinfo=timezone(
                timedelta(hours=7)
            ),
        ),
        maximum_allowed_lag=timedelta(
            hours=2
        ),
    )

    assert report.lag == timedelta(
        hours=1,
        minutes=5,
    )
    assert report.is_fresh is True


def test_analyzer_marks_stale_dataset_as_not_fresh() -> None:
    connection = _build_connection()

    connection.execute(
        """
        INSERT INTO price_bar VALUES
        (
            'XAUUSD',
            '1h',
            '2026-07-14 20:00:00',
            'twelve_data'
        )
        """
    )

    analyzer = DatasetFreshnessAnalyzer(
        connection
    )

    report = analyzer.analyze(
        symbol="XAUUSD",
        timeframe="1h",
        source="twelve_data",
        reference_time=datetime(
            2026,
            7,
            15,
            0,
            5,
            tzinfo=timezone.utc,
        ),
        maximum_allowed_lag=timedelta(
            hours=2
        ),
    )

    assert report.lag == timedelta(
        hours=4,
        minutes=5,
    )
    assert report.is_fresh is False


@pytest.mark.parametrize(
    "has_matching_dataset",
    [
        True,
        False,
    ],
)
def test_analyzer_rejects_naive_reference_time(
    has_matching_dataset: bool,
) -> None:
    connection = _build_connection()

    if has_matching_dataset:
        connection.execute(
            """
            INSERT INTO price_bar VALUES
            (
                'XAUUSD',
                '1h',
                '2026-07-14 23:00:00',
                'twelve_data'
            )
            """
        )

    analyzer = DatasetFreshnessAnalyzer(
        connection
    )

    with pytest.raises(
        ValueError,
        match="reference_time must be timezone-aware",
    ):
        analyzer.analyze(
            symbol="XAUUSD",
            timeframe="1h",
            source="twelve_data",
            reference_time=datetime(
                2026,
                7,
                15,
                0,
                5,
            ),
            maximum_allowed_lag=timedelta(
                hours=2
            ),
        )


def test_analyzer_marks_empty_dataset_as_not_fresh() -> None:
    connection = _build_connection()

    analyzer = DatasetFreshnessAnalyzer(
        connection
    )

    report = analyzer.analyze(
        symbol="XAUUSD",
        timeframe="1h",
        source="twelve_data",
        reference_time=datetime(
            2026,
            7,
            15,
            0,
            5,
            tzinfo=timezone.utc,
        ),
        maximum_allowed_lag=timedelta(
            hours=2
        ),
    )

    assert report.latest_timestamp is None
    assert report.lag is None
    assert report.is_fresh is False


def test_analyzer_filters_by_symbol_timeframe_and_source() -> None:
    connection = _build_connection()

    connection.execute(
        """
        INSERT INTO price_bar VALUES
        (
            'XAUUSD',
            '1h',
            '2026-07-14 22:00:00',
            'twelve_data'
        ),
        (
            'EURUSD',
            '1h',
            '2026-07-14 23:00:00',
            'twelve_data'
        ),
        (
            'XAUUSD',
            '1min',
            '2026-07-14 23:30:00',
            'twelve_data'
        ),
        (
            'XAUUSD',
            '1h',
            '2026-07-14 23:45:00',
            'other_source'
        )
        """
    )

    analyzer = DatasetFreshnessAnalyzer(
        connection
    )

    report = analyzer.analyze(
        symbol="XAUUSD",
        timeframe="1h",
        source="twelve_data",
        reference_time=datetime(
            2026,
            7,
            15,
            0,
            0,
            tzinfo=timezone.utc,
        ),
        maximum_allowed_lag=timedelta(
            hours=3
        ),
    )

    assert report.latest_timestamp == datetime(
        2026,
        7,
        14,
        22,
        0,
    )


def test_analyzer_rejects_negative_maximum_allowed_lag() -> None:
    connection = _build_connection()

    analyzer = DatasetFreshnessAnalyzer(
        connection
    )

    try:
        analyzer.analyze(
            symbol="XAUUSD",
            timeframe="1h",
            source="twelve_data",
            reference_time=datetime(
                2026,
                7,
                15,
                tzinfo=timezone.utc,
            ),
            maximum_allowed_lag=timedelta(
                hours=-1
            ),
        )
    except ValueError as error:
        assert str(error) == (
            "maximum_allowed_lag must not be negative"
        )
    else:
        raise AssertionError(
            "expected ValueError"
        )
