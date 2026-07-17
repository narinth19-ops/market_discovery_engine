from __future__ import annotations

from pathlib import Path
from zipfile import ZipFile

import pytest

import scripts.merge_histdata_year as runner

from src.datasource.histdata_monthly_merger import (
    HistDataMonthlyMergeResult,
)


class SpyHistDataMonthlyMerger:
    def __init__(self) -> None:
        self.input_paths: list[Path] | None = None
        self.output_path: Path | None = None
        self.expected_year: int | None = None

    def merge(
        self,
        *,
        input_paths,
        output_path: Path,
        expected_year: int,
    ) -> HistDataMonthlyMergeResult:
        self.input_paths = list(input_paths)
        self.output_path = output_path
        self.expected_year = expected_year

        return HistDataMonthlyMergeResult(
            input_file_count=len(self.input_paths),
            input_row_count=4,
            output_row_count=4,
            duplicate_row_count=0,
            first_timestamp="20260101 180000",
            last_timestamp="20260227 165800",
        )


def write_zip(
    path: Path,
    *,
    csv_name: str,
    rows: list[str],
) -> None:
    with ZipFile(path, "w") as archive:
        archive.writestr(
            csv_name,
            "\n".join(rows) + "\n",
        )
        archive.writestr(
            csv_name.replace(".csv", ".txt"),
            "HistData metadata",
        )


def test_run_extracts_monthly_csvs_and_delegates_to_merger(
    tmp_path: Path,
) -> None:
    input_dir = tmp_path / "downloads"
    output_path = (
        tmp_path
        / "unzipped"
        / "xauusd_2026"
        / "DAT_ASCII_XAUUSD_M1_2026.csv"
    )
    input_dir.mkdir()

    write_zip(
        input_dir / "HISTDATA_COM_ASCII_XAUUSD_M1202602.zip",
        csv_name="DAT_ASCII_XAUUSD_M1_202602.csv",
        rows=[
            (
                "20260201 180600;"
                "4817.598000;4817.598000;"
                "4817.598000;4817.598000;0"
            ),
        ],
    )
    write_zip(
        input_dir / "HISTDATA_COM_ASCII_XAUUSD_M1202601.zip",
        csv_name="DAT_ASCII_XAUUSD_M1_202601.csv",
        rows=[
            (
                "20260101 180000;"
                "4323.698000;4332.848000;"
                "4323.698000;4328.198000;0"
            ),
        ],
    )

    merger = SpyHistDataMonthlyMerger()

    result = runner.run(
        input_dir=input_dir,
        output_path=output_path,
        expected_year=2026,
        symbol="XAUUSD",
        interval="M1",
        merger=merger,
    )

    assert result.output_row_count == 4
    assert merger.expected_year == 2026
    assert merger.output_path == output_path
    assert merger.input_paths is not None
    assert [
        path.name
        for path in merger.input_paths
    ] == [
        "DAT_ASCII_XAUUSD_M1_202601.csv",
        "DAT_ASCII_XAUUSD_M1_202602.csv",
    ]

    for path in merger.input_paths:
        assert path.exists()


def test_run_rejects_directory_without_matching_zip_files(
    tmp_path: Path,
) -> None:
    input_dir = tmp_path / "downloads"
    input_dir.mkdir()

    with pytest.raises(
        ValueError,
        match="no matching ZIP files",
    ):
        runner.run(
            input_dir=input_dir,
            output_path=tmp_path / "output.csv",
            expected_year=2026,
            symbol="XAUUSD",
            interval="M1",
        )


def test_run_rejects_zip_with_unexpected_csv_name(
    tmp_path: Path,
) -> None:
    input_dir = tmp_path / "downloads"
    input_dir.mkdir()

    write_zip(
        input_dir / "HISTDATA_COM_ASCII_XAUUSD_M1202601.zip",
        csv_name="DAT_ASCII_XAGUSD_M1_202601.csv",
        rows=[
            (
                "20260101 180000;"
                "30.000000;31.000000;"
                "29.000000;30.500000;0"
            ),
        ],
    )

    with pytest.raises(
        ValueError,
        match="expected exactly one matching CSV",
    ):
        runner.run(
            input_dir=input_dir,
            output_path=tmp_path / "output.csv",
            expected_year=2026,
            symbol="XAUUSD",
            interval="M1",
        )


def test_run_rejects_duplicate_month_archives(
    tmp_path: Path,
) -> None:
    input_dir = tmp_path / "downloads"
    input_dir.mkdir()

    for suffix in ("a", "b"):
        write_zip(
            input_dir / (
                "HISTDATA_COM_ASCII_"
                f"XAUUSD_M1202601_{suffix}.zip"
            ),
            csv_name="DAT_ASCII_XAUUSD_M1_202601.csv",
            rows=[
                (
                    "20260101 180000;"
                    "4323.698000;4332.848000;"
                    "4323.698000;4328.198000;0"
                ),
            ],
        )

    with pytest.raises(
        ValueError,
        match="duplicate month 202601",
    ):
        runner.run(
            input_dir=input_dir,
            output_path=tmp_path / "output.csv",
            expected_year=2026,
            symbol="XAUUSD",
            interval="M1",
        )


def test_script_can_be_executed_directly_from_project_root() -> None:
    import subprocess
    import sys

    project_root = Path(__file__).resolve().parents[2]
    script_path = project_root / "scripts" / "merge_histdata_year.py"

    completed = subprocess.run(
        [
            sys.executable,
            str(script_path),
            "--help",
        ],
        cwd=project_root,
        capture_output=True,
        text=True,
        check=False,
    )

    assert completed.returncode == 0, completed.stderr
    assert "Merge monthly HistData ZIP archives" in completed.stdout
