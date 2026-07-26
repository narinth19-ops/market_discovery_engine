from __future__ import annotations

import datetime as datetime_module
import runpy
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import pytest


@pytest.mark.parametrize(
    "duckdb_timezone",
    [
        "UTC",
        "Asia/Bangkok",
    ],
)
def test_import_histdata_stores_canonical_utc_timestamps(
    duckdb_timezone: str,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    csv_path = (
        tmp_path
        / "data/unzipped/xauusd_2015"
        / "DAT_ASCII_XAUUSD_M1_2015.csv"
    )
    csv_path.parent.mkdir(parents=True)
    csv_path.write_text(
        "20150102;030405;2640.10;2645.20;"
        "2638.30;2643.40;10\n",
        encoding="utf-8",
    )

    connection = duckdb.connect(":memory:")
    connection.execute(
        "SET TimeZone = ?",
        [duckdb_timezone],
    )
    connection.execute(
        """
        CREATE TABLE price_bar (
            symbol TEXT NOT NULL,
            timeframe TEXT NOT NULL,
            timestamp TIMESTAMP NOT NULL,
            open DOUBLE NOT NULL,
            high DOUBLE NOT NULL,
            low DOUBLE NOT NULL,
            close DOUBLE NOT NULL,
            volume DOUBLE,
            source TEXT NOT NULL,
            ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    fixed_ingested_at = datetime(
        2026,
        1,
        3,
        6,
        7,
        8,
        tzinfo=timezone.utc,
    )

    class FrozenDateTime(datetime):
        @classmethod
        def now(cls, tz=None):
            if tz is None:
                return fixed_ingested_at.replace(tzinfo=None)
            return fixed_ingested_at.astimezone(tz)

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        duckdb,
        "connect",
        lambda *args, **kwargs: connection,
    )
    monkeypatch.setattr(
        datetime_module,
        "datetime",
        FrozenDateTime,
    )

    repository_root = Path(__file__).resolve().parents[2]
    runpy.run_path(
        repository_root / "src/pipeline/import_histdata_m1_to_h1.py",
        run_name=f"import_histdata_m1_to_h1_{duckdb_timezone}",
    )

    row = connection.execute(
        """
        SELECT
            symbol,
            timeframe,
            timestamp,
            source,
            ingested_at
        FROM price_bar
        """
    ).fetchone()

    assert row == (
        "XAUUSD",
        "1h",
        datetime(2015, 1, 2, 3),
        "histdata",
        datetime(2026, 1, 3, 6, 7, 8),
    )
    assert row[2].tzinfo is None
    assert row[4].tzinfo is None
