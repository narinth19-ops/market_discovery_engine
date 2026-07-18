from __future__ import annotations

import random

import numpy as np
import pandas as pd


class StreamingQuantileEstimator:
    def __init__(
        self,
        quantiles: tuple[float, ...],
        sample_size: int,
        seed: int | None = None,
    ) -> None:
        if not quantiles:
            raise ValueError(
                "quantiles must not be empty"
            )

        if any(
            quantile <= 0 or quantile >= 1
            for quantile in quantiles
        ):
            raise ValueError(
                "quantiles must be between zero and one"
            )

        if any(
            left >= right
            for left, right in zip(
                quantiles,
                quantiles[1:],
            )
        ):
            raise ValueError(
                "quantiles must be strictly increasing"
            )

        if sample_size <= 0:
            raise ValueError(
                "sample_size must be greater than zero"
            )

        self._quantiles = quantiles
        self.sample_size = sample_size
        self._random = random.Random(seed)

        self._sample: list[float] = []
        self._count = 0


    @property
    def configured_quantiles(
        self,
    ) -> tuple[float, ...]:
        return self._quantiles

    def update(
        self,
        values: pd.Series,
    ) -> None:
        if not isinstance(values, pd.Series):
            raise TypeError(
                "values must be a pandas Series"
            )

        if not pd.api.types.is_numeric_dtype(values):
            raise TypeError(
                "values must be numeric"
            )

        for value in values.dropna():
            self._count += 1

            value = float(value)

            if len(self._sample) < self.sample_size:
                self._sample.append(value)
                continue

            index = self._random.randrange(
                self._count
            )

            if index < self.sample_size:
                self._sample[index] = value

    def quantiles(self) -> tuple[float, ...]:
        if not self._sample:
            raise ValueError(
                "no values have been observed"
            )

        result = np.quantile(
            np.asarray(self._sample),
            self._quantiles,
        )

        return tuple(
            float(value)
            for value in result.tolist()
        )
