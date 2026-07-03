from dataclasses import dataclass


@dataclass(slots=True)
class ValidationReport:
    rows: int

    missing_required_columns: list[str]

    duplicate_timestamps: int

    missing_values: int

    ohlc_errors: int

    timestamp_sorted: bool

    timestamp_utc: bool

    is_valid: bool
