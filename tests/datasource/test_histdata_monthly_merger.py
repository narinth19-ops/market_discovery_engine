from __future__ import annotations

from pathlib import Path

import pytest

from src.datasource.histdata_monthly_merger import (
    HistDataMonthlyMerger,
)


def write_month(
    path: Path,
    rows: list[str],
) -> None:
    path.write_text(
        "\n".join(rows) + "\n",
        encoding="utf-8",
    )


def test_merge_combines_months_in_timestamp_order(
    tmp_path: Path,
) -> None:
    january = tmp_path / "DAT_ASCII_XAUUSD_M1_202601.csv"
    february = tmp_path / "DAT_ASCII_XAUUSD_M1_202602.csv"
    output = tmp_path / "DAT_ASCII_XAUUSD_M1_2026.csv"

    write_month(
        january,
        [
            (
                "20260130 165700;"
                "4884.035000;4890.215000;"
                "4883.105000;4889.388000;0"
            ),
            (
                "20260130 165800;"
                "4889.308000;4895.615000;"
                "4883.198000;4891.195000;0"
            ),
        ],
    )

    write_month(
        february,
        [
            (
                "20260201 180600;"
                "4817.598000;4817.598000;"
                "4817.598000;4817.598000;0"
            ),
            (
                "20260201 180800;"
                "4820.748000;4820.748000;"
                "4820.748000;4820.748000;0"
            ),
        ],
    )

    result = HistDataMonthlyMerger().merge(
        input_paths=[
            february,
            january,
        ],
        output_path=output,
        expected_year=2026,
    )

    assert result.input_file_count == 2
    assert result.input_row_count == 4
    assert result.output_row_count == 4
    assert result.duplicate_row_count == 0
    assert result.first_timestamp == "20260130 165700"
    assert result.last_timestamp == "20260201 180800"

    assert output.read_text(
        encoding="utf-8",
    ).splitlines() == [
        (
            "20260130 165700;"
            "4884.035000;4890.215000;"
            "4883.105000;4889.388000;0"
        ),
        (
            "20260130 165800;"
            "4889.308000;4895.615000;"
            "4883.198000;4891.195000;0"
        ),
        (
            "20260201 180600;"
            "4817.598000;4817.598000;"
            "4817.598000;4817.598000;0"
        ),
        (
            "20260201 180800;"
            "4820.748000;4820.748000;"
            "4820.748000;4820.748000;0"
        ),
    ]


def test_merge_removes_duplicate_timestamps(
    tmp_path: Path,
) -> None:
    first = tmp_path / "DAT_ASCII_XAUUSD_M1_202601.csv"
    second = tmp_path / "DAT_ASCII_XAUUSD_M1_202602.csv"
    output = tmp_path / "DAT_ASCII_XAUUSD_M1_2026.csv"

    duplicate_row = (
        "20260201 180600;"
        "4817.598000;4817.598000;"
        "4817.598000;4817.598000;0"
    )

    write_month(
        first,
        [
            (
                "20260130 165800;"
                "4889.308000;4895.615000;"
                "4883.198000;4891.195000;0"
            ),
            duplicate_row,
        ],
    )

    write_month(
        second,
        [
            duplicate_row,
            (
                "20260201 180800;"
                "4820.748000;4820.748000;"
                "4820.748000;4820.748000;0"
            ),
        ],
    )

    result = HistDataMonthlyMerger().merge(
        input_paths=[
            first,
            second,
        ],
        output_path=output,
        expected_year=2026,
    )

    assert result.input_row_count == 4
    assert result.output_row_count == 3
    assert result.duplicate_row_count == 1

    assert (
        output.read_text(
            encoding="utf-8",
        ).splitlines().count(
            duplicate_row
        )
        == 1
    )


def test_merge_rejects_invalid_column_count(
    tmp_path: Path,
) -> None:
    source = tmp_path / "DAT_ASCII_XAUUSD_M1_202601.csv"
    output = tmp_path / "DAT_ASCII_XAUUSD_M1_2026.csv"

    write_month(
        source,
        [
            "20260101 180000;4323.698000;4332.848000",
        ],
    )

    with pytest.raises(
        ValueError,
        match="expected 6 columns",
    ):
        HistDataMonthlyMerger().merge(
            input_paths=[source],
            output_path=output,
            expected_year=2026,
        )


def test_merge_rejects_timestamp_outside_expected_year(
    tmp_path: Path,
) -> None:
    source = tmp_path / "DAT_ASCII_XAUUSD_M1_202601.csv"
    output = tmp_path / "DAT_ASCII_XAUUSD_M1_2026.csv"

    write_month(
        source,
        [
            (
                "20251231 235900;"
                "4323.698000;4332.848000;"
                "4323.698000;4328.198000;0"
            ),
        ],
    )

    with pytest.raises(
        ValueError,
        match="outside expected year 2026",
    ):
        HistDataMonthlyMerger().merge(
            input_paths=[source],
            output_path=output,
            expected_year=2026,
        )


def test_merge_rejects_invalid_ohlc_relationship(
    tmp_path: Path,
) -> None:
    source = tmp_path / "DAT_ASCII_XAUUSD_M1_202601.csv"
    output = tmp_path / "DAT_ASCII_XAUUSD_M1_2026.csv"

    write_month(
        source,
        [
            (
                "20260101 180000;"
                "4323.698000;4300.000000;"
                "4323.000000;4328.198000;0"
            ),
        ],
    )

    with pytest.raises(
        ValueError,
        match="invalid OHLC",
    ):
        HistDataMonthlyMerger().merge(
            input_paths=[source],
            output_path=output,
            expected_year=2026,
        )
