from __future__ import annotations

from pathlib import Path

import duckdb

from src.datasource.histdata_reader import read_histdata
from src.pipeline.canonicalizer import canonicalize_histdata
from src.pipeline.validator import validate_dataframe
from src.pipeline.resampler import resample_ohlc
from src.database.loader import insert_price_bars
from src.database.catalog import update_dataset_catalog


def load_histdata(
    con: duckdb.DuckDBPyConnection,
    csv_path: Path,
    symbol: str,
    source: str = "histdata",
) -> int:
    raw = read_histdata(csv_path)

    df = canonicalize_histdata(
        raw,
        symbol=symbol,
        timeframe="1min",
        source=source,
    )

    report = validate_dataframe(df)

    if not report.is_valid:
        raise ValueError(report)

    total = 0

    for tf in [
        "1min",
        "5min",
        "15min",
        "30min",
        "1h",
        "4h",
        "1d",
    ]:
        if tf == "1min":
            out = df.copy()
        else:
            out = resample_ohlc(df, tf)

        total += insert_price_bars(con, out)
        update_dataset_catalog(con, out)

    return total
