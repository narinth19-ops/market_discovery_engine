from statistics import fmean, stdev
from typing import Sequence


class OneSampleEffectSize:
    """Calculate one-sample Cohen's d against a reference mean."""

    def calculate(
        self,
        outcomes: Sequence[float],
        reference_mean: float = 0.0,
    ) -> float:
        sample_mean = fmean(outcomes)
        sample_standard_deviation = stdev(outcomes)

        if sample_standard_deviation == 0:
            raise ValueError(
                "outcomes standard deviation invalid"
            )

        return (
            sample_mean - reference_mean
        ) / sample_standard_deviation
