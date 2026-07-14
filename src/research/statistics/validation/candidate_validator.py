from __future__ import annotations

import pandas as pd

from src.research.statistics.effect_size import (
    OneSampleEffectSize,
)
from src.research.statistics.p_value import (
    OneSampleEdgeTest,
)
from src.research.statistics.validation.result import (
    StatisticalValidationResult,
)


class CandidateStatisticalValidator:
    def validate(
        self,
        candidate: str,
        outcomes: pd.Series,
    ) -> StatisticalValidationResult:
        if not candidate:
            raise ValueError(
                "candidate cannot be empty"
            )

        if outcomes.empty:
            raise ValueError(
                "outcomes cannot be empty"
            )

        edge_test = OneSampleEdgeTest()
        effect_size_calculator = OneSampleEffectSize()

        p_value = edge_test.calculate(
            outcomes
        )

        effect_size = effect_size_calculator.calculate(
            outcomes
        )

        return StatisticalValidationResult(
            candidate=candidate,
            sample_size=len(outcomes),
            mean_return=float(outcomes.mean()),
            effect_size=effect_size,
            p_value=p_value,
            adjusted_p_value=None,
            is_significant=None,
            methods_applied=(
                "one_sample_edge_test",
            ),
        )
