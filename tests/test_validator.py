from datetime import timezone

import pandas as pd

from src.pipeline.validator import validate_dataframe


def test_valid_dataframe_passes():
    df = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2024-01-01 00:00:00",
                    "2024-01-01 01:00:00",
                ],
                utc=True,
            ),
            "open": [100.0, 101.0],
            "high": [105.0, 106.0],
            "low": [99.0, 100.0],
            "close": [102.0, 103.0],
            "volume": [0.0, 0.0],
        }
    )

    report = validate_dataframe(df)

    assert report["is_valid"] is True
    assert report["rows"] == 2
    assert report["duplicate_timestamps"] == 0
    assert report["ohlc_errors"] == 0
    assert report["timestamp_sorted"] is True
    assert report["timestamp_utc"] is True


def test_duplicate_timestamp_fails():
    df = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2024-01-01 00:00:00",
                    "2024-01-01 00:00:00",
                ],
                utc=True,
            ),
            "open": [100.0, 101.0],
            "high": [105.0, 106.0],
            "low": [99.0, 100.0],
            "close": [102.0, 103.0],
        }
    )

    report = validate_dataframe(df)

    assert report["is_valid"] is False
    assert report["duplicate_timestamps"] == 1


def test_invalid_ohlc_fails():
    df = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                ["2024-01-01 00:00:00"],
                utc=True,
            ),
            "open": [100.0],
            "high": [95.0],
            "low": [99.0],
            "close": [102.0],
        }
    )

    report = validate_dataframe(df)

    assert report["is_valid"] is False
    assert report["ohlc_errors"] == 1


def test_unsorted_timestamp_fails():
    df = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2024-01-01 01:00:00",
                    "2024-01-01 00:00:00",
                ],
                utc=True,
            ),
            "open": [101.0, 100.0],
            "high": [106.0, 105.0],
            "low": [100.0, 99.0],
            "close": [103.0, 102.0],
        }
    )

    report = validate_dataframe(df)

    assert report["is_valid"] is False
    assert report["timestamp_sorted"] is False
