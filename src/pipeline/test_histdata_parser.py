from pathlib import Path
import pandas as pd

CSV = Path("data/unzipped/xauusd_2015/DAT_ASCII_XAUUSD_M1_2015.csv")

df = pd.read_csv(
    CSV,
    sep=";",
    header=None,
    names=[
        "datetime",
        "open",
        "high",
        "low",
        "close",
        "volume",
    ],
)

# เพิ่มส่วนนี้
df["timestamp"] = pd.to_datetime(
    df["datetime"],
    format="%Y%m%d %H%M%S",
    utc=True,
)

print(df[["datetime", "timestamp"]].head())
print()
print(df[["datetime", "timestamp"]].tail())
