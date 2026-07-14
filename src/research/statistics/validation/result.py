from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class StatisticalValidationResult:
    frame: pd.DataFrame
    methods_applied: tuple[str, ...]
