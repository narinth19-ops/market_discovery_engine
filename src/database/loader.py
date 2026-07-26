from __future__ import annotations

import duckdb
import pandas as pd

from src.database.timestamp import (
    canonicalize_utc_for_duckdb,
)


def insert_price_bars(
    con: duckdb.DuckDBPyConnection,
    df: pd.DataFrame,
) -> int:
    """
    Insert dataframe into price_bar table.
    """

    bars = df.copy(
        deep=False,
    )
    bars["timestamp"] = bars[
        "timestamp"
    ].map(
        canonicalize_utc_for_duckdb
    )

    con.register("bars", bars)

    con.execute(
        """
        INSERT INTO price_bar (
            symbol,
            timeframe,
            timestamp,
            open,
            high,
            low,
            close,
            volume,
            source
        )
        SELECT
            symbol,
            timeframe,
            timestamp,
            open,
            high,
            low,
            close,
            volume,
            source
        FROM bars
        """
    )

    return len(df)
