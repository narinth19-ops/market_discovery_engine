from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.datasource.histdata_reader import (
    read_histdata,
)


def read_histdata_market_frame(
    csv_path: str | Path,
) -> pd.DataFrame:
    raw = read_histdata(csv_path)

    frame = raw.copy()

    frame["timestamp"] = pd.to_datetime(
        frame["datetime"]
    )

    frame = frame.drop(
        columns=["datetime"]
    )

    frame = frame.set_index(
        "timestamp"
    )

    return frame[
        [
            "open",
            "high",
            "low",
            "close",
            "volume",
        ]
    ]
