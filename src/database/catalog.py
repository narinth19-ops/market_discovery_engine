from __future__ import annotations

import duckdb
import pandas as pd

from src.database.timestamp import (
    canonicalize_utc_for_duckdb,
)


def update_dataset_catalog(
    con: duckdb.DuckDBPyConnection,
    df: pd.DataFrame,
    timezone: str = "UTC",
) -> None:
    if df.empty:
        raise ValueError("Cannot catalog empty dataframe")

    grouped = (
        df.groupby(["symbol", "timeframe", "source"], as_index=False)
        .agg(
            first_bar=("timestamp", "min"),
            last_bar=("timestamp", "max"),
            row_count=("timestamp", "count"),
        )
    )

    for row in grouped.itertuples(index=False):
        con.execute(
            """
            DELETE FROM dataset
            WHERE symbol = ?
            AND timeframe = ?
            AND source = ?
            """,
            [row.symbol, row.timeframe, row.source],
        )

        next_id = con.sql(
            "SELECT COALESCE(MAX(dataset_id), 0) + 1 FROM dataset"
        ).fetchone()[0]

        con.execute(
            """
            INSERT INTO dataset (
                dataset_id,
                symbol,
                timeframe,
                source,
                timezone,
                first_bar,
                last_bar,
                row_count
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                next_id,
                row.symbol,
                row.timeframe,
                row.source,
                timezone,
                canonicalize_utc_for_duckdb(
                    row.first_bar
                ),
                canonicalize_utc_for_duckdb(
                    row.last_bar
                ),
                int(row.row_count),
            ],
        )
