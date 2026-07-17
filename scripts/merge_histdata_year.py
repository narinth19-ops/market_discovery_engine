from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from zipfile import ZipFile

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.datasource.histdata_monthly_merger import (
    HistDataMonthlyMergeResult,
    HistDataMonthlyMerger,
)


def run(
    *,
    input_dir: Path,
    output_path: Path,
    expected_year: int,
    symbol: str,
    interval: str,
    merger: HistDataMonthlyMerger | None = None,
) -> HistDataMonthlyMergeResult:
    input_dir = Path(input_dir)
    output_path = Path(output_path)

    normalized_symbol = symbol.upper()
    normalized_interval = interval.upper()

    archive_pattern = re.compile(
        rf"{re.escape(normalized_symbol)}_?"
        rf"{re.escape(normalized_interval)}"
        rf"(?P<month>{expected_year}\d{{2}})",
        re.IGNORECASE,
    )
    csv_pattern = re.compile(
        rf"^DAT_ASCII_"
        rf"{re.escape(normalized_symbol)}_"
        rf"{re.escape(normalized_interval)}_"
        rf"(?P<month>{expected_year}\d{{2}})\.csv$",
        re.IGNORECASE,
    )

    matching_archives: list[tuple[str, Path]] = []

    for archive_path in sorted(input_dir.glob("*.zip")):
        match = archive_pattern.search(archive_path.stem)

        if match is None:
            continue

        matching_archives.append(
            (
                match.group("month"),
                archive_path,
            )
        )

    if not matching_archives:
        raise ValueError(
            f"no matching ZIP files found in {input_dir}"
        )

    archives_by_month: dict[str, Path] = {}

    for month, archive_path in matching_archives:
        existing = archives_by_month.get(month)

        if existing is not None:
            raise ValueError(
                f"duplicate month {month}: "
                f"{existing.name}, {archive_path.name}"
            )

        archives_by_month[month] = archive_path

    extraction_dir = (
        output_path.parent
        / ".histdata_monthly_extract"
        / str(expected_year)
    )
    extraction_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    extracted_paths: list[Path] = []

    for month in sorted(archives_by_month):
        archive_path = archives_by_month[month]

        with ZipFile(archive_path, "r") as archive:
            matching_members = []

            for member in archive.infolist():
                if member.is_dir():
                    continue

                member_name = Path(member.filename).name
                match = csv_pattern.fullmatch(member_name)

                if (
                    match is not None
                    and match.group("month") == month
                ):
                    matching_members.append(member)

            if len(matching_members) != 1:
                raise ValueError(
                    f"{archive_path}: expected exactly one "
                    "matching CSV"
                )

            member = matching_members[0]
            destination = (
                extraction_dir
                / Path(member.filename).name
            )

            with archive.open(member, "r") as source:
                with destination.open("wb") as target:
                    while True:
                        chunk = source.read(1024 * 1024)

                        if not chunk:
                            break

                        target.write(chunk)

            extracted_paths.append(destination)

    active_merger = (
        merger
        if merger is not None
        else HistDataMonthlyMerger()
    )

    return active_merger.merge(
        input_paths=extracted_paths,
        output_path=output_path,
        expected_year=expected_year,
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Merge monthly HistData ZIP archives "
            "into one yearly CSV file."
        )
    )
    parser.add_argument(
        "--input-dir",
        type=Path,
        required=True,
    )
    parser.add_argument(
        "--output-path",
        type=Path,
        required=True,
    )
    parser.add_argument(
        "--year",
        type=int,
        required=True,
    )
    parser.add_argument(
        "--symbol",
        default="XAUUSD",
    )
    parser.add_argument(
        "--interval",
        default="M1",
    )

    return parser


def main() -> None:
    args = build_parser().parse_args()

    result = run(
        input_dir=args.input_dir,
        output_path=args.output_path,
        expected_year=args.year,
        symbol=args.symbol,
        interval=args.interval,
    )

    print(f"Input files: {result.input_file_count}")
    print(f"Input rows: {result.input_row_count}")
    print(f"Output rows: {result.output_row_count}")
    print(f"Duplicate rows: {result.duplicate_row_count}")
    print(f"First timestamp: {result.first_timestamp}")
    print(f"Last timestamp: {result.last_timestamp}")


if __name__ == "__main__":
    main()
