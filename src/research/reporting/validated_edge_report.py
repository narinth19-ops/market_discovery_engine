from dataclasses import dataclass

import pandas as pd

from src.research.scoring.validated_edge_result import (
    ValidatedEdgeResult,
)


@dataclass(frozen=True)
class ValidatedEdgeReport:

    results: list[ValidatedEdgeResult]

    @property
    def count(self) -> int:
        return len(self.results)

    def to_frame(self) -> pd.DataFrame:
        rows = [
            {
                "candidate_id": result.candidate_id,
                "statistical_score": (
                    result.statistical_score
                ),
                "robustness_score": (
                    result.robustness_score
                ),
                "economic_score": (
                    result.economic_score
                ),
                "reliability_score": (
                    result.reliability_score
                ),
                "final_score": (
                    result.final_score
                ),
                "classification": (
                    result.classification.value
                ),
            }
            for result in self.results
        ]

        return pd.DataFrame(rows)
