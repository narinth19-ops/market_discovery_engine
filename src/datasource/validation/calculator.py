from datetime import datetime


_TIMEFRAME_HOURS = {
    "1h": 1,
}


def calculate_coverage_ratio(
    *,
    row_count: int,
    start_time: datetime,
    end_time: datetime,
    timeframe: str,
) -> float:

    if timeframe not in _TIMEFRAME_HOURS:
        raise ValueError(
            f"Unsupported timeframe: {timeframe}"
        )

    total_seconds = (
        end_time - start_time
    ).total_seconds()

    expected_bars = (
        total_seconds
        /
        (_TIMEFRAME_HOURS[timeframe] * 3600)
    )

    if expected_bars <= 0:
        return 0.0

    ratio = row_count / expected_bars

    return min(
        ratio,
        1.0,
    )
