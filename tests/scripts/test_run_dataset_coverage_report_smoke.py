from pathlib import Path

import duckdb

from scripts import run_dataset_coverage_report


def test_main_smoke_with_duckdb(
    tmp_path,
    monkeypatch,
    capsys,
):

    db_path = tmp_path / "market.duckdb"

    connection = duckdb.connect(
        str(db_path)
    )

    connection.execute(
        """
        CREATE TABLE price_bar(
            symbol TEXT,
            timeframe TEXT,
            timestamp TIMESTAMP,
            source TEXT
        )
        """
    )

    connection.execute(
        """
        INSERT INTO price_bar VALUES
        (
            'XAUUSD',
            '1h',
            '2026-01-01 00:00:00',
            'twelve_data'
        )
        """
    )

    connection.close()

    monkeypatch.setattr(
        run_dataset_coverage_report,
        "DATABASE_PATH",
        str(db_path),
    )
    run_dataset_coverage_report.main()

    output = capsys.readouterr().out

    assert "XAUUSD" in output
