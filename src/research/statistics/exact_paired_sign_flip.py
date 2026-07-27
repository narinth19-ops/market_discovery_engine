from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from math import fsum, isfinite
from numbers import Real
from typing import Sequence


@dataclass(frozen=True)
class ExactPairedSignFlipResult:
    statistic: float
    p_value: float
    permutation_count: int
    fold_count: int


class ExactPairedSignFlipTest:
    """Exact two-sided sign-flip test of paired mean differences."""

    MAX_FOLD_COUNT = 20

    def compute(
        self,
        differences: Sequence[float],
    ) -> ExactPairedSignFlipResult:
        if not differences:
            raise ValueError(
                "differences cannot be empty"
            )

        values = self._validated_values(
            differences
        )
        fold_count = len(values)

        if fold_count > self.MAX_FOLD_COUNT:
            raise ValueError(
                "exact enumeration supports at most "
                f"{self.MAX_FOLD_COUNT} differences"
            )

        values.sort()
        exact_values = tuple(
            Fraction.from_float(value)
            for value in values
        )
        observed_sum = abs(sum(exact_values))
        permutation_count = 1 << fold_count
        extreme_count = 0

        for signs in product(
            (-1, 1),
            repeat=fold_count,
        ):
            signed_sum = sum(
                (
                    sign * value
                    for sign, value in zip(
                        signs,
                        exact_values,
                        strict=True,
                    )
                ),
                start=Fraction(),
            )
            if abs(signed_sum) >= observed_sum:
                extreme_count += 1

        return ExactPairedSignFlipResult(
            statistic=self._stable_mean(values),
            p_value=extreme_count / permutation_count,
            permutation_count=permutation_count,
            fold_count=fold_count,
        )

    @staticmethod
    def _validated_values(
        differences: Sequence[float],
    ) -> list[float]:
        values: list[float] = []

        for difference in differences:
            if (
                isinstance(difference, bool)
                or not isinstance(difference, Real)
            ):
                raise TypeError(
                    "differences must contain only real numbers"
                )

            value = float(difference)
            if not isfinite(value):
                raise ValueError(
                    "differences must contain only finite values"
                )
            values.append(value)

        return values

    @staticmethod
    def _stable_mean(
        values: Sequence[float],
    ) -> float:
        scale = max(
            abs(value)
            for value in values
        )
        if scale == 0.0:
            return 0.0

        return (
            fsum(
                value / scale
                for value in values
            )
            / len(values)
            * scale
        )
