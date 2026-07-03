from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.stats import t


@dataclass(slots=True)
class ConfidenceInterval:
    mean: float
    lower: float
    upper: float


class Confidence:

    @staticmethod
    def mean(
        sample,
        confidence: float = 0.95,
    ) -> ConfidenceInterval:

        sample = np.asarray(sample)

        n = len(sample)

        mean = np.mean(sample)

        std = np.std(sample, ddof=1)

        se = std / np.sqrt(n)

        h = se * t.ppf(
            (1 + confidence) / 2,
            n - 1,
        )

        return ConfidenceInterval(
            mean=float(mean),
            lower=float(mean - h),
            upper=float(mean + h),
        )
