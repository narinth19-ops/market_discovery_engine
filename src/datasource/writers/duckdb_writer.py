from __future__ import annotations

import duckdb

from src.database.timestamp import (
    canonicalize_utc_for_duckdb,
)
from src.datasource.providers.market_bar import MarketBar


class DuckDBHistoricalBarWriter:
    def __init__(
        self,
        connection: duckdb.DuckDBPyConnection,
    ) -> None:
        self._connection = connection

    def write_bars(
        self,
        bars: list[MarketBar],
    ) -> None:
        if not bars:
            return

        rows = [
            (
                bar.symbol,
                bar.interval,
                canonicalize_utc_for_duckdb(
                    bar.timestamp
                ),
                bar.open,
                bar.high,
                bar.low,
                bar.close,
                bar.volume,
                bar.provider,
            )
            for bar in bars
        ]

        self._connection.executemany(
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
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            rows,
        )
