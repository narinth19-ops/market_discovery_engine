from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(slots=True)
class BootstrapResult:
    mean: float
    lower: float
    upper: float


class Bootstrap:

    @staticmethod
    def mean(
        sample,
        n_bootstrap: int = 1000,
        confidence: float = 0.95,
    ) -> BootstrapResult:

        sample = np.asarray(sample)

        means = []

        for _ in range(n_bootstrap):

            resample = np.random.choice(
                sample,
                size=len(sample),
                replace=True,
            )

            means.append(resample.mean())

        alpha = 1 - confidence

        lower = np.percentile(
            means,
            100 * alpha / 2,
        )

        upper = np.percentile(
            means,
            100 * (1 - alpha / 2),
        )

        return BootstrapResult(
            mean=float(np.mean(sample)),
            lower=float(lower),
            upper=float(upper),
        )
