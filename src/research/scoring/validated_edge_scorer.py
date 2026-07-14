from src.research.scoring.validated_edge_result import (
    ValidatedEdgeClassification,
    ValidatedEdgeResult,
)


class ValidatedEdgeScorer:
    STATISTICAL_WEIGHT = 0.4
    ROBUSTNESS_WEIGHT = 0.4
    ECONOMIC_WEIGHT = 0.2

    def score_input(
        self,
        score_input,
    ) -> ValidatedEdgeResult:
        return self.score(
            candidate_id=score_input.candidate_id,
            statistical_score=score_input.statistical_score,
            robustness_score=score_input.robustness_score,
            economic_score=score_input.economic_score,
            reliability_score=score_input.reliability_score,
        )

    def score(
        self,
        candidate_id: str,
        statistical_score: float,
        robustness_score: float,
        economic_score: float,
        reliability_score: float,
    ) -> ValidatedEdgeResult:
        final_score = (
            statistical_score
            * self.STATISTICAL_WEIGHT
            +
            robustness_score
            * self.ROBUSTNESS_WEIGHT
            +
            economic_score
            * self.ECONOMIC_WEIGHT
        )

        classification = (
            self._classify(final_score)
        )

        return ValidatedEdgeResult(
            candidate_id=candidate_id,
            statistical_score=statistical_score,
            robustness_score=robustness_score,
            economic_score=economic_score,
            reliability_score=reliability_score,
            final_score=final_score,
            classification=classification,
        )

    def _classify(
        self,
        score: float,
    ) -> ValidatedEdgeClassification:

        if score >= 80:
            return (
                ValidatedEdgeClassification.STRONG_EDGE
            )

        if score >= 65:
            return (
                ValidatedEdgeClassification.VALIDATED_EDGE
            )

        if score >= 45:
            return (
                ValidatedEdgeClassification.INTERESTING
            )

        return (
            ValidatedEdgeClassification.REJECTED
        )
