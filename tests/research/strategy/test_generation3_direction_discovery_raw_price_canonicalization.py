from pathlib import Path

import pandas as pd
import pytest

from src.research.strategy.generation3_direction_discovery_execution import (
    load_raw_prices,
)
from src.research.strategy.generation3_direction_discovery_runtime import (
    ForwardReturnMaterializer,
)


def _write(path: Path, rows: list[str]) -> Path:
    path.write_text("\n".join(rows) + "\n", encoding="utf-8")
    return path


def test_load_raw_prices_collapses_exact_identical_duplicate_ohlcv_rows(
    tmp_path: Path,
) -> None:
    path = _write(
        tmp_path / "DAT_ASCII_XAUUSD_M1_2020.csv",
        [
            "20200101 000000;100;101;99;100;0",
            "20200101 000100;100;102;99;101;0",
            "20200101 000100;100;102;99;101;0",
            "20200101 000200;101;103;100;102;0",
        ],
    )

    result = load_raw_prices([path])

    assert result["timestamp"].tolist() == list(
        pd.to_datetime(
            [
                "2020-01-01 00:00:00",
                "2020-01-01 00:01:00",
                "2020-01-01 00:02:00",
            ]
        )
    )
    assert result["close"].tolist() == [100.0, 101.0, 102.0]
    assert not result["timestamp"].duplicated().any()


def test_load_raw_prices_fails_closed_on_conflicting_duplicate_close(
    tmp_path: Path,
) -> None:
    path = _write(
        tmp_path / "DAT_ASCII_XAUUSD_M1_2020.csv",
        [
            "20200101 000000;100;101;99;100;0",
            "20200101 000100;100;102;99;101;0",
            "20200101 000100;100;102;99;101.5;0",
            "20200101 000200;101;103;100;102;0",
        ],
    )

    with pytest.raises(
        ValueError,
        match="conflicting duplicate timestamp",
    ):
        load_raw_prices([path])


def test_load_raw_prices_fails_closed_when_nonclose_ohlcv_conflicts(
    tmp_path: Path,
) -> None:
    path = _write(
        tmp_path / "DAT_ASCII_XAUUSD_M1_2020.csv",
        [
            "20200101 000000;100;101;99;100;0",
            "20200101 000100;100;102;99;101;0",
            # Same timestamp and same close, but HIGH differs.
            "20200101 000100;100;999;99;101;0",
            "20200101 000200;101;103;100;102;0",
        ],
    )

    with pytest.raises(
        ValueError,
        match="conflicting duplicate timestamp",
    ):
        load_raw_prices([path])


def test_exact_duplicate_copy_does_not_consume_source_bar_horizon_step(
    tmp_path: Path,
) -> None:
    rows: list[str] = []

    for minute in range(11):
        close = 100 + minute
        row = (
            f"20200101 00{minute:02d}00;"
            f"{close};{close};{close};{close};0"
        )
        rows.append(row)

        # Insert an exact redundant copy inside the horizon.
        if minute == 4:
            rows.append(row)

    path = _write(
        tmp_path / "DAT_ASCII_XAUUSD_M1_2020.csv",
        rows,
    )

    prices = load_raw_prices([path])

    result = ForwardReturnMaterializer(
        horizon=10
    ).materialize(
        pd.Series(
            [pd.Timestamp("2020-01-01 00:00:00")]
        ),
        prices,
    )

    assert len(prices) == 11
    assert result.loc[0, "failure_reason"] is None
    assert result.loc[0, "future_timestamp"] == pd.Timestamp(
        "2020-01-01 00:10:00"
    )
    assert result.loc[0, "future_close"] == 110.0
    assert result.loc[0, "forward_return"] == pytest.approx(0.10)


def test_canonicalized_result_is_deterministic_for_redundant_copy_position(
    tmp_path: Path,
) -> None:
    base = [
        "20200101 000000;100;100;100;100;0",
        "20200101 000100;101;101;101;101;0",
        "20200101 000200;102;102;102;102;0",
    ]

    first = _write(
        tmp_path / "first.csv",
        [
            base[0],
            base[1],
            base[1],
            base[2],
        ],
    )

    second = _write(
        tmp_path / "second.csv",
        [
            base[0],
            base[0],
            base[1],
            base[2],
        ],
    )

    a = load_raw_prices([first])
    b = load_raw_prices([second])

    pd.testing.assert_frame_equal(a, b)
