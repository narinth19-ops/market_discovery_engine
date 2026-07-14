from src.research.scoring.validated_edge_adapter import (
    ValidatedEdgeScoreInput,
)

from src.research.scoring.validated_edge_result import (
    ValidatedEdgeClassification,
)

from src.research.scoring.validated_edge_scorer import (
    ValidatedEdgeScorer,
)


def test_scorer_accepts_score_input_contract() -> None:
    scorer = ValidatedEdgeScorer()

    score_input = ValidatedEdgeScoreInput(
        candidate_id="session=london__atr_regime=high",
        statistical_score=80.0,
        robustness_score=75.0,
        economic_score=70.0,
        reliability_score=90.0,
    )

    result = scorer.score_input(
        score_input
    )

    assert result.candidate_id == (
        "session=london__atr_regime=high"
    )

    assert result.final_score == 76.0

    assert (
        result.classification
        == ValidatedEdgeClassification.VALIDATED_EDGE
    )
