import os
import requests
import pandas as pd
import duckdb
from datetime import datetime, timezone

from src.database.timestamp import canonicalize_utc_for_duckdb

API_KEY = os.getenv("TWELVEDATA_API_KEY")
if not API_KEY:
    raise RuntimeError("TWELVEDATA_API_KEY not set")

SYMBOL = "XAU/USD"
TIMEFRAME = "1h"
SOURCE = "twelvedata"

url = "https://api.twelvedata.com/time_series"

params = {
    "symbol": SYMBOL,
    "interval": TIMEFRAME,
    "outputsize": 5000,
    "timezone": "UTC",
    "format": "JSON",
    "apikey": API_KEY,
}

r = requests.get(url, params=params, timeout=30)
data = r.json()

if data.get("status") == "error":
    raise RuntimeError(data.get("message"))

df = pd.DataFrame(data["values"])
df["timestamp"] = pd.to_datetime(df["datetime"], utc=True)

df["symbol"] = "XAUUSD"
df["timeframe"] = "1h"
df["source"] = SOURCE
df["ingested_at"] = datetime.now(timezone.utc)

for col in ["open", "high", "low", "close"]:
    df[col] = pd.to_numeric(df[col])

df["volume"] = None

df = df[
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

df["timestamp"] = df["timestamp"].map(
    canonicalize_utc_for_duckdb
)
df["ingested_at"] = df["ingested_at"].map(
    canonicalize_utc_for_duckdb
)

con = duckdb.connect("database/market.duckdb")

con.execute("""
DELETE FROM price_bar
WHERE symbol = 'XAUUSD'
AND timeframe = '1h'
AND source = 'twelvedata'
""")

con.register("df", df)

con.execute("""
INSERT INTO price_bar
SELECT * FROM df
""")

print("Imported rows:", len(df))
print("Start:", df["timestamp"].min())
print("End:", df["timestamp"].max())
