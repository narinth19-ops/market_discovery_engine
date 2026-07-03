from __future__ import annotations

import pandas as pd

from src.models.validation_report import ValidationReport


REQUIRED_COLUMNS = [
    "timestamp",
    "open",
    "high",
    "low",
    "close",
]


def validate_dataframe(df: pd.DataFrame) -> ValidationReport:

    report = ValidationReport(
        rows=len(df),
        missing_required_columns=[],
        duplicate_timestamps=0,
        missing_values=0,
        ohlc_errors=0,
        timestamp_sorted=False,
        timestamp_utc=False,
        is_valid=False,
    )

    for col in REQUIRED_COLUMNS:
        if col not in df.columns:
            report.missing_required_columns.append(col)

    if report.missing_required_columns:
        return report

    report.duplicate_timestamps = int(
        df["timestamp"].duplicated().sum()
    )

    report.missing_values = int(
        df[REQUIRED_COLUMNS].isna().sum().sum()
    )

    report.timestamp_sorted = bool(
        df["timestamp"].is_monotonic_increasing
    )

    report.timestamp_utc = bool(
        getattr(df["timestamp"].dt, "tz", None)
        is not None
    )

    invalid = (
        (df["high"] < df["low"])
        | (df["high"] < df["open"])
        | (df["high"] < df["close"])
        | (df["low"] > df["open"])
        | (df["low"] > df["close"])
    )

    report.ohlc_errors = int(invalid.sum())

    report.is_valid = (
        len(report.missing_required_columns) == 0
        and report.duplicate_timestamps == 0
        and report.missing_values == 0
        and report.ohlc_errors == 0
        and report.timestamp_sorted
        and report.timestamp_utc
    )

    return report
