from src.research.scoring.validated_edge_adapter import (
    ValidatedEdgeScoreInput,
)

from src.research.scoring.validated_edge_scoring_policy import (
    ValidatedEdgeScoringPolicy,
)


class ValidatedEdgeEvidenceAdapter:

    def __init__(
        self,
        scoring_policy: ValidatedEdgeScoringPolicy,
    ) -> None:
        self.scoring_policy = scoring_policy

    def build_score_input(
        self,
        candidate_id: str,
        statistical_result,
        robustness_result,
        mean_r: float,
        profit_factor: float,
        years_tested: int,
    ) -> ValidatedEdgeScoreInput:

        return self.scoring_policy.build_score_input(
            candidate_id=candidate_id,
            p_value=statistical_result.p_value,
            effect_size=statistical_result.effect_size,
            statistical_power=statistical_result.statistical_power,
            bootstrap_ci_lower=(
                statistical_result.bootstrap_ci_lower
            ),
            robustness_score=(
                robustness_result.robustness_score
            ),
            survival_rate=(
                robustness_result.survival_rate
            ),
            mean_r=mean_r,
            profit_factor=profit_factor,
            sample_size=(
                statistical_result.sample_size
            ),
            years_tested=years_tested,
        )
