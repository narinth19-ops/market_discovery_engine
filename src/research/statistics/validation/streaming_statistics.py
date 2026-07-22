from __future__ import annotations

import math


class StreamingStatistics:
    def __init__(self) -> None:
        self.count = 0
        self._sum = 0.0
        self._sum_squared = 0.0

    def add(
        self,
        value: float,
    ) -> None:
        self.count += 1
        self._sum += float(value)
        self._sum_squared += float(value) ** 2

    def mean(self) -> float:
        if self.count == 0:
            raise ValueError(
                "statistics is empty"
            )

        return self._sum / self.count

    def variance(self) -> float:
        if self.count < 2:
            raise ValueError(
                "statistics requires at least two samples"
            )

        mean = self.mean()

        return (
            self._sum_squared
            - self.count * mean * mean
        ) / (
            self.count - 1
        )

    def standard_deviation(self) -> float:
        return math.sqrt(
            self.variance()
        )

    def effect_size(
        self,
        reference_mean: float = 0.0,
    ) -> float:
        standard_deviation = (
            self.standard_deviation()
        )

        if (
            not math.isfinite(standard_deviation)
            or standard_deviation == 0
        ):
            raise ValueError(
                "statistics standard deviation invalid"
            )

        return (
            self.mean()
            - reference_mean
        ) / standard_deviation


    def p_value(
        self,
        reference_mean: float = 0.0,
    ) -> float:
        from scipy import stats

        if self.count < 2:
            raise ValueError(
                "statistics requires at least two samples"
            )

        standard_deviation = (
            self.standard_deviation()
        )

        if (
            not math.isfinite(standard_deviation)
            or standard_deviation == 0
        ):
            raise ValueError(
                "statistics standard deviation invalid"
            )

        standard_error = (
            standard_deviation
            / math.sqrt(self.count)
        )

        t_statistic = (
            self.mean()
            - reference_mean
        ) / standard_error

        return float(
            stats.t.sf(
                t_statistic,
                df=self.count - 1,
            )
        )


    def statistical_power(
        self,
        alpha: float = 0.05,
    ) -> float:
        from statsmodels.stats.power import TTestPower

        if self.count < 2:
            raise ValueError(
                "statistics requires at least two samples"
            )

        standard_deviation = (
            self.standard_deviation()
        )

        if (
            not math.isfinite(standard_deviation)
            or standard_deviation == 0
        ):
            raise ValueError(
                "statistics standard deviation invalid"
            )

        effect_size = (
            self.mean()
            / standard_deviation
        )

        power = TTestPower().solve_power(
            effect_size=effect_size,
            nobs=self.count,
            alpha=alpha,
            alternative="larger",
        )

        power = float(power)

        if not math.isfinite(power):
            raise ValueError(
                "invalid statistical power"
            )

        return min(
            max(power, 0.0),
            1.0,
        )
