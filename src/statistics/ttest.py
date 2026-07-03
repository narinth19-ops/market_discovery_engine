from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.stats import ttest_ind


@dataclass(slots=True)
class TTestResult:
    statistic: float
    p_value: float
    significant: bool


class TTest:

    @staticmethod
    def compare(
        sample_a,
        sample_b,
        alpha: float = 0.05,
    ) -> TTestResult:

        statistic, p_value = ttest_ind(
            sample_a,
            sample_b,
            equal_var=False,
            nan_policy="omit",
        )

        return TTestResult(
            statistic=float(statistic),
            p_value=float(p_value),
            significant=bool(p_value < alpha),
        )
