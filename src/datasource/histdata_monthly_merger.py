from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class HistDataMonthlyMergeResult:
    input_file_count: int
    input_row_count: int
    output_row_count: int
    duplicate_row_count: int
    first_timestamp: str
    last_timestamp: str


class HistDataMonthlyMerger:
    def merge(
        self,
        *,
        input_paths: Iterable[Path],
        output_path: Path,
        expected_year: int,
    ) -> HistDataMonthlyMergeResult:
        paths = sorted(
            (Path(path) for path in input_paths),
            key=lambda path: path.name,
        )

        if not paths:
            raise ValueError("at least one input path is required")

        rows_by_timestamp: dict[str, str] = {}
        input_row_count = 0
        duplicate_row_count = 0

        for path in paths:
            with path.open(
                "r",
                encoding="utf-8",
            ) as source:
                previous_timestamp: str | None = None

                for line_number, raw_line in enumerate(
                    source,
                    start=1,
                ):
                    line = raw_line.rstrip("\r\n")

                    if not line:
                        continue

                    input_row_count += 1

                    timestamp = self._validate_row(
                        row=line,
                        source_path=path,
                        line_number=line_number,
                        expected_year=expected_year,
                    )

                    if (
                        previous_timestamp is not None
                        and timestamp <= previous_timestamp
                    ):
                        raise ValueError(
                            f"{path}:{line_number}: "
                            "timestamps must be strictly increasing"
                        )

                    previous_timestamp = timestamp

                    existing = rows_by_timestamp.get(timestamp)

                    if existing is not None:
                        if existing != line:
                            raise ValueError(
                                f"{path}:{line_number}: "
                                f"conflicting duplicate timestamp "
                                f"{timestamp}"
                            )

                        duplicate_row_count += 1
                        continue

                    rows_by_timestamp[timestamp] = line

        if not rows_by_timestamp:
            raise ValueError("no data rows were found")

        ordered_timestamps = sorted(rows_by_timestamp)

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        with output_path.open(
            "w",
            encoding="utf-8",
            newline="\n",
        ) as destination:
            for timestamp in ordered_timestamps:
                destination.write(
                    rows_by_timestamp[timestamp]
                )
                destination.write("\n")

        return HistDataMonthlyMergeResult(
            input_file_count=len(paths),
            input_row_count=input_row_count,
            output_row_count=len(ordered_timestamps),
            duplicate_row_count=duplicate_row_count,
            first_timestamp=ordered_timestamps[0],
            last_timestamp=ordered_timestamps[-1],
        )

    @staticmethod
    def _validate_row(
        *,
        row: str,
        source_path: Path,
        line_number: int,
        expected_year: int,
    ) -> str:
        columns = row.split(";")

        if len(columns) != 6:
            raise ValueError(
                f"{source_path}:{line_number}: "
                f"expected 6 columns, got {len(columns)}"
            )

        timestamp_text = columns[0]

        try:
            timestamp = datetime.strptime(
                timestamp_text,
                "%Y%m%d %H%M%S",
            )
        except ValueError as exc:
            raise ValueError(
                f"{source_path}:{line_number}: "
                f"invalid timestamp {timestamp_text!r}"
            ) from exc

        if timestamp.year != expected_year:
            raise ValueError(
                f"{source_path}:{line_number}: "
                f"timestamp {timestamp_text} is outside "
                f"expected year {expected_year}"
            )

        try:
            open_price = float(columns[1])
            high_price = float(columns[2])
            low_price = float(columns[3])
            close_price = float(columns[4])
            float(columns[5])
        except ValueError as exc:
            raise ValueError(
                f"{source_path}:{line_number}: "
                "OHLCV columns must be numeric"
            ) from exc

        if (
            high_price < max(
                open_price,
                close_price,
                low_price,
            )
            or low_price
            > min(
                open_price,
                close_price,
                high_price,
            )
        ):
            raise ValueError(
                f"{source_path}:{line_number}: "
                "invalid OHLC relationship"
            )

        return timestamp_text
