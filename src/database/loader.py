from __future__ import annotations

import duckdb
import pandas as pd


def insert_price_bars(
    con: duckdb.DuckDBPyConnection,
    df: pd.DataFrame,
) -> int:
    """
    Insert dataframe into price_bar table.
    """

    con.register("bars", df)

    con.execute(
        """
        INSERT INTO price_bar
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
