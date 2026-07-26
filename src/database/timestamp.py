from __future__ import annotations

from datetime import datetime, timezone


def canonicalize_utc_for_duckdb(
    timestamp: datetime,
) -> datetime:
    if timestamp.tzinfo is None:
        return timestamp

    return (
        timestamp
        .astimezone(timezone.utc)
        .replace(tzinfo=None)
    )
