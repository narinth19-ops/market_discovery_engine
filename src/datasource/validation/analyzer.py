from datetime import datetime, timedelta

from src.datasource.validation.calculator import (
    calculate_coverage_ratio,
)
from src.datasource.validation.coverage import (
    DatasetCoverageReport,
)
from src.datasource.validation.gap_classifier import (
    GapClassification,
    GapClassifier,
)
from src.datasource.validation.gaps import (
    find_missing_intervals,
)


def _timeframe_delta(
    timeframe: str,
) -> timedelta:
    if timeframe == "1h":
        return timedelta(hours=1)

    raise ValueError(
        f"Unsupported timeframe: {timeframe}"
    )


def _classify_missing_intervals(
    missing_intervals: list[datetime],
    *,
    timeframe: str,
    classifier: GapClassifier,
) -> list[GapClassification]:
    if not missing_intervals:
        return []

    interval = _timeframe_delta(timeframe)
    ordered = sorted(missing_intervals)

    classifications = []
    gap_start = ordered[0]
    gap_end = ordered[0]

    for timestamp in ordered[1:]:
        if timestamp == gap_end + interval:
            gap_end = timestamp
            continue

        classifications.append(
            classifier.classify(
                start=gap_start,
                end=gap_end,
            )
        )

        gap_start = timestamp
        gap_end = timestamp

    classifications.append(
        classifier.classify(
            start=gap_start,
            end=gap_end,
        )
    )

    return classifications


class DatasetCoverageAnalyzer:

    def __init__(
        self,
        connection,
        gap_classifier: GapClassifier | None = None,
    ) -> None:
        self._connection = connection
        self._gap_classifier = (
            gap_classifier or GapClassifier()
        )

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

        missing_intervals = find_missing_intervals(
            timestamps,
            timeframe=timeframe,
        )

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
                end_time=(
                    end_time
                    + _timeframe_delta(timeframe)
                ),
                timeframe=timeframe,
            ),
            missing_intervals=missing_intervals,
            gap_classifications=(
                _classify_missing_intervals(
                    missing_intervals,
                    timeframe=timeframe,
                    classifier=self._gap_classifier,
                )
            ),
        )
