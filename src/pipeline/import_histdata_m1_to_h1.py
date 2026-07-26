import pandas as pd
import duckdb
from datetime import datetime, timezone
from pathlib import Path

from src.database.timestamp import canonicalize_utc_for_duckdb

CSV_PATH = Path("data/unzipped/xauusd_2015/DAT_ASCII_XAUUSD_M1_2015.csv")

SYMBOL = "XAUUSD"
TIMEFRAME = "1h"
SOURCE = "histdata"

df = pd.read_csv(
    CSV_PATH,
    sep=";",
    header=None,
    names=["date", "time", "open", "high", "low", "close", "volume"],
)

df["timestamp"] = pd.to_datetime(
    df["date"].astype(str) + df["time"].astype(str).str.zfill(6),
    format="%Y%m%d%H%M%S",
    utc=True,
)

df = df[["timestamp", "open", "high", "low", "close", "volume"]]
df = df.sort_values("timestamp").drop_duplicates("timestamp")

for col in ["open", "high", "low", "close", "volume"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.dropna(subset=["open", "high", "low", "close"])

invalid = df[
    (df["high"] < df[["open", "close", "low"]].max(axis=1)) |
    (df["low"] > df[["open", "close", "high"]].min(axis=1))
]

if len(invalid) > 0:
    raise RuntimeError(f"Invalid OHLC rows found: {len(invalid)}")

df = df.set_index("timestamp")

h1 = df.resample("1h").agg({
    "open": "first",
    "high": "max",
    "low": "min",
    "close": "last",
    "volume": "sum",
}).dropna().reset_index()

h1["symbol"] = SYMBOL
h1["timeframe"] = TIMEFRAME
h1["source"] = SOURCE
h1["ingested_at"] = datetime.now(timezone.utc)

h1 = h1[
    [
        "symbol",
        "timeframe",
        "timestamp",
        "open",
        "high",
        "low",
        "close",
        "volume",
        "source",
        "ingested_at",
    ]
]

h1["timestamp"] = h1["timestamp"].map(
    canonicalize_utc_for_duckdb
)
h1["ingested_at"] = h1["ingested_at"].map(
    canonicalize_utc_for_duckdb
)

con = duckdb.connect("database/market.duckdb")

con.execute("""
DELETE FROM price_bar
WHERE symbol = 'XAUUSD'
AND timeframe = '1h'
AND source = 'histdata'
AND timestamp BETWEEN '2015-01-01' AND '2015-12-31 23:59:59'
""")

con.register("h1", h1)

con.execute("""
INSERT INTO price_bar
SELECT * FROM h1
""")

print("Imported H1 rows:", len(h1))
print("Start:", h1["timestamp"].min())
print("End:", h1["timestamp"].max())
