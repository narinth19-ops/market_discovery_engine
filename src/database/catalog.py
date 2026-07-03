from __future__ import annotations

import duckdb
import pandas as pd


def update_dataset_catalog(
    con: duckdb.DuckDBPyConnection,
    df: pd.DataFrame,
    timezone: str = "UTC",
) -> None:
    if df.empty:
        raise ValueError("Cannot catalog empty dataframe")

    symbol = df["symbol"].iloc[0]
    timeframe = df["timeframe"].iloc[0]
    source = df["source"].iloc[0]
    first_bar = df["timestamp"].min()
    last_bar = df["timestamp"].max()
    row_count = len(df)

    con.execute(
        """
        DELETE FROM dataset
        WHERE symbol = ?
        AND timeframe = ?
        AND source = ?
        """,
        [symbol, timeframe, source],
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
            symbol,
            timeframe,
            source,
            timezone,
            first_bar,
            last_bar,
            row_count,
        ],
    )
