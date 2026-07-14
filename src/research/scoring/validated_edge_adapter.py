from dataclasses import dataclass


@dataclass(frozen=True)
class ValidatedEdgeScoreInput:
    candidate_id: str

    statistical_score: float
    robustness_score: float
    economic_score: float
    reliability_score: float


class ValidatedEdgeScoringAdapter:

    def build_score_input(
        self,
        candidate_id: str,
        statistical_score: float,
        robustness_score: float,
        economic_score: float,
        reliability_score: float,
    ) -> ValidatedEdgeScoreInput:

        return ValidatedEdgeScoreInput(
            candidate_id=candidate_id,
            statistical_score=statistical_score,
            robustness_score=robustness_score,
            economic_score=economic_score,
            reliability_score=reliability_score,
        )
