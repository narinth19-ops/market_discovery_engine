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
            SELECT symbol, timeframe, timestamp, open, high, low, close, volume, source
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
        return self.con.sql("""
            SELECT symbol, timeframe, source, timezone, first_bar, last_bar, row_count
            FROM dataset
            ORDER BY symbol, timeframe, source
        """).fetchdf()

    def list_symbols(self) -> list[str]:
        rows = self.con.sql("""
            SELECT DISTINCT symbol
            FROM price_bar
            ORDER BY symbol
        """).fetchall()
        return [row[0] for row in rows]

    def list_timeframes(self, symbol: str | None = None) -> list[str]:
        if symbol is None:
            rows = self.con.sql("""
                SELECT DISTINCT timeframe
                FROM price_bar
                ORDER BY timeframe
            """).fetchall()
        else:
            rows = self.con.execute("""
                SELECT DISTINCT timeframe
                FROM price_bar
                WHERE symbol = ?
                ORDER BY timeframe
            """, [symbol]).fetchall()

        return [row[0] for row in rows]

    def dataset_summary(self) -> pd.DataFrame:
        return self.con.sql("""
            SELECT
                symbol,
                timeframe,
                source,
                COUNT(*) AS rows,
                MIN(timestamp) AS first_bar,
                MAX(timestamp) AS last_bar
            FROM price_bar
            GROUP BY symbol, timeframe, source
            ORDER BY symbol, timeframe, source
        """).fetchdf()
