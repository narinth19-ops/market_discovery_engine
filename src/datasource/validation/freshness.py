from dataclasses import dataclass
from datetime import datetime, timedelta, timezone


@dataclass(frozen=True)
class DatasetFreshnessReport:
    symbol: str
    timeframe: str
    source: str
    latest_timestamp: datetime | None
    reference_time: datetime
    maximum_allowed_lag: timedelta
    lag: timedelta | None
    is_fresh: bool


class DatasetFreshnessAnalyzer:
    def __init__(
        self,
        connection,
    ) -> None:
        self._connection = connection

    def analyze(
        self,
        *,
        symbol: str,
        timeframe: str,
        source: str,
        reference_time: datetime,
        maximum_allowed_lag: timedelta,
    ) -> DatasetFreshnessReport:
        if maximum_allowed_lag < timedelta(0):
            raise ValueError(
                "maximum_allowed_lag must not be negative"
            )

        if (
            reference_time.tzinfo is None
            or reference_time.utcoffset() is None
        ):
            raise ValueError(
                "reference_time must be timezone-aware"
            )

        row = self._connection.sql(
            """
            SELECT MAX(timestamp)
            FROM price_bar
            WHERE symbol = ?
              AND timeframe = ?
              AND source = ?
            """,
            params=[
                symbol,
                timeframe,
                source,
            ],
        ).fetchone()

        latest_timestamp = row[0]

        if latest_timestamp is None:
            return DatasetFreshnessReport(
                symbol=symbol,
                timeframe=timeframe,
                source=source,
                latest_timestamp=None,
                reference_time=reference_time,
                maximum_allowed_lag=maximum_allowed_lag,
                lag=None,
                is_fresh=False,
            )

        normalized_reference_time = (
            reference_time.astimezone(timezone.utc)
            .replace(tzinfo=None)
        )

        lag = (
            normalized_reference_time
            - latest_timestamp
        )

        return DatasetFreshnessReport(
            symbol=symbol,
            timeframe=timeframe,
            source=source,
            latest_timestamp=latest_timestamp,
            reference_time=reference_time,
            maximum_allowed_lag=maximum_allowed_lag,
            lag=lag,
            is_fresh=(
                lag <= maximum_allowed_lag
            ),
        )
