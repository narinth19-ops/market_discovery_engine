from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class StatisticalValidationResult:
    frame: pd.DataFrame | None = None

    candidate: str | None = None

    p_value: float | None = None

    adjusted_p_value: float | None = None

    is_significant: bool | None = None

    methods_applied: tuple[str, ...] = ()
