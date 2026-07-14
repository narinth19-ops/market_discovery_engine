from __future__ import annotations

import pandas as pd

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

        p_value = edge_test.calculate(
            outcomes
        )

        return StatisticalValidationResult(
            candidate=candidate,
            p_value=p_value,
            adjusted_p_value=None,
            is_significant=None,
            methods_applied=(
                "one_sample_edge_test",
            ),
        )
