from __future__ import annotations

from pathlib import Path

import pandas as pd


def read_histdata(csv_path: str | Path) -> pd.DataFrame:
    path = Path(csv_path)

    if not path.exists():
        raise FileNotFoundError(f"HistData file not found: {path}")

    return pd.read_csv(
        path,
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
