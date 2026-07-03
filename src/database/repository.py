from __future__ import annotations

import duckdb
import pandas as pd

from src.database.loader import insert_price_bars
from src.database.catalog import update_dataset_catalog


class MarketDataRepository:
    def __init__(self, con: duckdb.DuckDBPyConnection):
        self.con = con

    def insert_bars(self, df: pd.DataFrame) -> int:
        rows = insert_price_bars(self.con, df)
        update_dataset_catalog(self.con, df)
        return rows

    def load_bars(
        self,
        symbol: str,
        timeframe: str,
        start: str | None = None,
        end: str | None = None,
        source: str | None = None,
    ) -> pd.DataFrame:
        query = """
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
            FROM price_bar
            WHERE symbol = ?
            AND timeframe = ?
        """

        params = [symbol, timeframe]

        if start is not None:
            query += " AND timestamp >= ?"
            params.append(start)

        if end is not None:
            query += " AND timestamp <= ?"
            params.append(end)

        if source is not None:
            query += " AND source = ?"
            params.append(source)

        query += " ORDER BY timestamp"

        return self.con.execute(query, params).fetchdf()

    def list_datasets(self) -> pd.DataFrame:
        return self.con.sql(
            """
            SELECT
                symbol,
                timeframe,
                source,
                timezone,
                first_bar,
                last_bar,
                row_count
            FROM dataset
            ORDER BY symbol, timeframe, source
            """
        ).fetchdf()
