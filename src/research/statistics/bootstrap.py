from __future__ import annotations

import numpy as np
import pandas as pd


class BootstrapConfidenceIntervalMethod:
    def __init__(
        self,
        *,
        confidence_level: float = 0.95,
        n_resamples: int = 1000,
        random_seed: int | None = None,
    ) -> None:
        if not 0 < confidence_level < 1:
            raise ValueError(
                "confidence_level must be between zero and one"
            )

        if n_resamples <= 0:
            raise ValueError(
                "n_resamples must be greater than zero"
            )

        self._confidence_level = confidence_level
        self._n_resamples = n_resamples
        self._random_seed = random_seed

    def run(
        self,
        outcomes: pd.Series,
    ) -> dict[str, float]:
        if outcomes.empty:
            raise ValueError(
                "outcomes cannot be empty"
            )

        values = outcomes.to_numpy(
            dtype=float
        )

        if not np.isfinite(values).all():
            raise ValueError(
                "outcomes must contain only finite values"
            )

        rng = np.random.default_rng(
            self._random_seed
        )

        bootstrap_means: list[float] = []

        sample_size = len(values)

        for _ in range(self._n_resamples):
            sample = rng.choice(
                values,
                size=sample_size,
                replace=True,
            )

            bootstrap_means.append(
                float(
                    np.mean(sample)
                )
            )

        alpha = 1 - self._confidence_level

        lower_percentile = (
            alpha / 2
        ) * 100

        upper_percentile = (
            1 - alpha / 2
        ) * 100

        interval = np.percentile(
            bootstrap_means,
            [
                lower_percentile,
                upper_percentile,
            ],
        )

        return {
            "bootstrap_ci_lower": float(
                interval[0]
            ),
            "bootstrap_ci_upper": float(
                interval[1]
            ),
        }
