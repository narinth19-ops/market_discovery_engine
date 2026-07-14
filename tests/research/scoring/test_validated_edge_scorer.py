from src.research.scoring.validated_edge_scorer import (
    ValidatedEdgeScorer,
)
from src.research.scoring.validated_edge_result import (
    ValidatedEdgeClassification,
)


def test_validated_edge_scorer_creates_validated_edge_result() -> None:
    scorer = ValidatedEdgeScorer()

    result = scorer.score(
        candidate_id="session=london__atr_regime=high",
        statistical_score=80.0,
        robustness_score=75.0,
        economic_score=70.0,
        reliability_score=90.0,
    )

    assert result.candidate_id == (
        "session=london__atr_regime=high"
    )

    assert result.statistical_score == 80.0
    assert result.robustness_score == 75.0
    assert result.economic_score == 70.0
    assert result.reliability_score == 90.0

    assert result.final_score == 76.0

    assert (
        result.classification
        == ValidatedEdgeClassification.VALIDATED_EDGE
    )
