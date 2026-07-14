from src.research.scoring.validated_edge_adapter import (
    ValidatedEdgeScoreInput,
)


class ValidatedEdgeScoringPolicy:

    def build_score_input(
        self,
        candidate_id: str,
        p_value: float,
        effect_size: float,
        statistical_power: float,
        bootstrap_ci_lower: float,
        robustness_score: float,
        survival_rate: float,
        mean_r: float,
        profit_factor: float,
        sample_size: int,
        years_tested: int,
    ) -> ValidatedEdgeScoreInput:

        statistical_score = (
            self._score_p_value(p_value) * 0.30
            +
            self._normalize(effect_size, 0, 1) * 100 * 0.25
            +
            self._normalize(
                statistical_power,
                0,
                1,
            ) * 100 * 0.25
            +
            self._normalize(
                bootstrap_ci_lower,
                -1,
                1,
            ) * 100 * 0.20
        )

        robustness_score_final = (
            self._clamp(robustness_score) * 0.60
            +
            self._clamp(survival_rate * 100) * 0.40
        )

        economic_score = (
            self._normalize(
                mean_r,
                -1,
                1,
            ) * 100 * 0.50
            +
            self._normalize(
                profit_factor,
                0,
                3,
            ) * 100 * 0.50
        )

        reliability_score = (
            self._normalize(
                sample_size,
                0,
                1000,
            ) * 100 * 0.60
            +
            self._normalize(
                years_tested,
                0,
                5,
            ) * 100 * 0.40
        )

        return ValidatedEdgeScoreInput(
            candidate_id=candidate_id,
            statistical_score=self._clamp(
                statistical_score
            ),
            robustness_score=self._clamp(
                robustness_score_final
            ),
            economic_score=self._clamp(
                economic_score
            ),
            reliability_score=self._clamp(
                reliability_score
            ),
        )

    def _score_p_value(
        self,
        p_value: float,
    ) -> float:
        if p_value <= 0.01:
            return 1.0

        if p_value <= 0.05:
            return 0.75

        if p_value <= 0.10:
            return 0.5

        return 0.0

    def _normalize(
        self,
        value: float,
        minimum: float,
        maximum: float,
    ) -> float:
        if value <= minimum:
            return 0.0

        if value >= maximum:
            return 1.0

        return (
            (value - minimum)
            /
            (maximum - minimum)
        )

    def _clamp(
        self,
        value: float,
    ) -> float:
        return max(
            0.0,
            min(
                100.0,
                value,
            ),
        )
