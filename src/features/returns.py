from __future__ import annotations

import numpy as np
import pandas as pd


def add_returns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add simple return and log return features.
    """
    out = df.copy()

    out["return"] = out["close"].pct_change()
    out["log_return"] = np.log(out["close"]).diff()

    return out
