from __future__ import annotations

import datetime as datetime_module
import runpy
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import pytest
import requests


@pytest.mark.parametrize(
    "duckdb_timezone",
    [
        "UTC",
        "Asia/Bangkok",
    ],
)
def test_import_twelvedata_stores_canonical_utc_timestamps(
    duckdb_timezone: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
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

    class StubResponse:
        def json(self):
            return {
                "values": [
                    {
                        "datetime": "2026-01-02 03:04:05",
                        "open": "2640.10",
                        "high": "2645.20",
                        "low": "2638.30",
                        "close": "2643.40",
                    }
                ]
            }

    monkeypatch.setenv("TWELVEDATA_API_KEY", "test-api-key")
    monkeypatch.setattr(
        requests,
        "get",
        lambda *args, **kwargs: StubResponse(),
    )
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
        repository_root / "src/importers/import_twelvedata.py",
        run_name=f"import_twelvedata_{duckdb_timezone}",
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
        datetime(2026, 1, 2, 3, 4, 5),
        "twelvedata",
        datetime(2026, 1, 3, 6, 7, 8),
    )
    assert row[2].tzinfo is None
    assert row[4].tzinfo is None
