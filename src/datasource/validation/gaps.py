from datetime import datetime, timedelta


_TIMEFRAME_DELTAS = {
    "1h": timedelta(hours=1),
}


def find_missing_intervals(
    timestamps: list[datetime],
    *,
    timeframe: str,
) -> list[datetime]:

    if timeframe not in _TIMEFRAME_DELTAS:
        raise ValueError(
            f"Unsupported timeframe: {timeframe}"
        )

    if not timestamps:
        return []

    ordered = sorted(timestamps)

    interval = _TIMEFRAME_DELTAS[timeframe]

    missing = []

    current = ordered[0]

    existing = set(ordered)

    while current <= ordered[-1]:
        if current not in existing:
            missing.append(current)

        current += interval

    return missing
