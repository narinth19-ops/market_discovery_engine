from __future__ import annotations

import pandas as pd

from src.research.statistics.effect_size import (
    OneSampleEffectSize,
)
from src.research.statistics.statistical_power import (
    StatisticalPowerMethod,
)
from src.research.statistics.p_value import (
    OneSampleEdgeTest,
)
from src.research.statistics.validation.method_pipeline import (
    NamedStatisticalMethod,
    StatisticalMethodPipeline,
)
from src.research.statistics.validation.result import (
    StatisticalValidationResult,
)


def build_default_statistical_method_pipeline(
) -> StatisticalMethodPipeline:
    return StatisticalMethodPipeline(
        methods=(
            NamedStatisticalMethod(
                metric_name="p_value",
                calculator=OneSampleEdgeTest(),
            ),
            NamedStatisticalMethod(
                metric_name="effect_size",
                calculator=OneSampleEffectSize(),
            ),
            NamedStatisticalMethod(
                metric_name="statistical_power",
                calculator=StatisticalPowerMethod(),
            ),
        )
    )


class CandidateStatisticalValidator:
    def validate(
        self,
        candidate: str,
        outcomes: pd.Series,
        *,
        min_samples: int = 1,
    ) -> StatisticalValidationResult:
        if not candidate:
            raise ValueError(
                "candidate cannot be empty"
            )

        if outcomes.empty:
            raise ValueError(
                "outcomes cannot be empty"
            )

        if min_samples <= 0:
            raise ValueError(
                "min_samples must be greater than zero"
            )

        sample_size = len(outcomes)

        if sample_size < min_samples:
            raise ValueError(
                "outcomes does not meet minimum sample size"
            )

        metrics = (
            build_default_statistical_method_pipeline().run(
                outcomes
            )
        )

        return StatisticalValidationResult(
            candidate=candidate,
            sample_size=sample_size,
            mean_return=float(outcomes.mean()),
            effect_size=metrics["effect_size"],
            statistical_power=metrics.get(
                "statistical_power"
            ),
            bootstrap_ci_lower=metrics.get(
                "bootstrap_ci_lower"
            ),
            bootstrap_ci_upper=metrics.get(
                "bootstrap_ci_upper"
            ),
            p_value=metrics["p_value"],
            adjusted_p_value=None,
            is_significant=None,
            methods_applied=(
                "one_sample_edge_test",
            ),
        )
