from __future__ import annotations

from dataclasses import dataclass
from math import fsum, isfinite, sqrt
from numbers import Real
from typing import Sequence


@dataclass(frozen=True)
class SelfNormalizedMeanResult:
    evaluable: bool
    statistic: float | None
    score_mean: float
    self_normalizer: float
    lattice_length: int
    supported_count: int
    reason: str | None


class SelfNormalizedMeanStatistic:
    """Self-normalized mean statistic on an explicit calendar lattice."""

    def compute(
        self,
        scores: Sequence[float | None],
        *,
        lattice_length: int,
    ) -> SelfNormalizedMeanResult:
        if (
            isinstance(lattice_length, bool)
            or not isinstance(lattice_length, int)
        ):
            raise TypeError(
                "lattice_length must be an integer"
            )
        if lattice_length <= 0:
            raise ValueError(
                "lattice_length must be positive"
            )
        if lattice_length != len(scores):
            raise ValueError(
                "lattice_length must equal the score lattice length"
            )

        score_lattice: list[float] = []
        supported_count = 0

        for score in scores:
            if score is None:
                score_lattice.append(0.0)
                continue
            if isinstance(score, bool) or not isinstance(score, Real):
                raise TypeError(
                    "supported scores must be real numbers"
                )

            value = float(score)
            if not isfinite(value):
                raise ValueError(
                    "supported scores must be finite"
                )

            score_lattice.append(value)
            supported_count += 1

        if supported_count == 0:
            raise ValueError(
                "score lattice must contain a supported score"
            )

        score_mean = fsum(score_lattice) / lattice_length
        if not isfinite(score_mean):
            return SelfNormalizedMeanResult(
                evaluable=False,
                statistic=None,
                score_mean=score_mean,
                self_normalizer=float("nan"),
                lattice_length=lattice_length,
                supported_count=supported_count,
                reason="numerical_result_not_finite",
            )

        cumulative = 0.0
        squared_cumulative: list[float] = []
        for score in score_lattice:
            cumulative += score - score_mean
            squared_cumulative.append(
                cumulative * cumulative
            )

        self_normalizer = (
            fsum(squared_cumulative)
            / (lattice_length * lattice_length)
        )

        if not isfinite(self_normalizer):
            return SelfNormalizedMeanResult(
                evaluable=False,
                statistic=None,
                score_mean=score_mean,
                self_normalizer=self_normalizer,
                lattice_length=lattice_length,
                supported_count=supported_count,
                reason="numerical_result_not_finite",
            )

        if self_normalizer <= 0.0:
            return SelfNormalizedMeanResult(
                evaluable=False,
                statistic=None,
                score_mean=score_mean,
                self_normalizer=self_normalizer,
                lattice_length=lattice_length,
                supported_count=supported_count,
                reason="self_normalizer_not_positive",
            )

        statistic = (
            sqrt(lattice_length)
            * score_mean
            / sqrt(self_normalizer)
        )
        if not isfinite(statistic):
            return SelfNormalizedMeanResult(
                evaluable=False,
                statistic=None,
                score_mean=score_mean,
                self_normalizer=self_normalizer,
                lattice_length=lattice_length,
                supported_count=supported_count,
                reason="numerical_result_not_finite",
            )

        return SelfNormalizedMeanResult(
            evaluable=True,
            statistic=statistic,
            score_mean=score_mean,
            self_normalizer=self_normalizer,
            lattice_length=lattice_length,
            supported_count=supported_count,
            reason=None,
        )
