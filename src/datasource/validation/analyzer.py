from datetime import datetime

from src.datasource.validation.coverage import (
    DatasetCoverageReport,
)

from src.datasource.validation.calculator import (
    calculate_coverage_ratio,
)

from src.datasource.validation.gaps import (
    find_missing_intervals,
)


from datetime import timedelta


def _timeframe_delta(
    timeframe: str,
) -> timedelta:
    if timeframe == "1h":
        return timedelta(hours=1)

    raise ValueError(
        f"Unsupported timeframe: {timeframe}"
    )


class DatasetCoverageAnalyzer:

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
    ) -> DatasetCoverageReport:

        row = self._connection.sql(
            """
            SELECT
                COUNT(*) AS row_count,
                MIN(timestamp) AS start_time,
                MAX(timestamp) AS end_time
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

        row_count = row[0]
        start_time = row[1]
        end_time = row[2]

        timestamps = [
            item[0]
            for item in self._connection.sql(
                """
                SELECT timestamp
                FROM price_bar
                WHERE symbol = ?
                  AND timeframe = ?
                  AND source = ?
                ORDER BY timestamp
                """,
                params=[
                    symbol,
                    timeframe,
                    source,
                ],
            ).fetchall()
        ]

        return DatasetCoverageReport(
            symbol=symbol,
            timeframe=timeframe,
            source=source,
            row_count=row_count,
            start_time=start_time,
            end_time=end_time,
            coverage_ratio=calculate_coverage_ratio(
                row_count=row_count,
                start_time=start_time,
                end_time=end_time + _timeframe_delta(timeframe),
                timeframe=timeframe,
            ),
            missing_intervals=find_missing_intervals(
                timestamps,
                timeframe=timeframe,
            ),
        )
