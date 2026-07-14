from src.research.scoring.validated_edge_result import (
    ValidatedEdgeClassification,
)
from src.research.scoring.validated_edge_scorer import (
    ValidatedEdgeScorer,
)


def test_score_above_80_is_strong_edge() -> None:
    scorer = ValidatedEdgeScorer()

    result = scorer.score(
        candidate_id="candidate_strong",
        statistical_score=100.0,
        robustness_score=100.0,
        economic_score=100.0,
        reliability_score=100.0,
    )

    assert (
        result.classification
        == ValidatedEdgeClassification.STRONG_EDGE
    )


def test_score_between_65_and_80_is_validated_edge() -> None:
    scorer = ValidatedEdgeScorer()

    result = scorer.score(
        candidate_id="candidate_validated",
        statistical_score=80.0,
        robustness_score=75.0,
        economic_score=70.0,
        reliability_score=90.0,
    )

    assert (
        result.classification
        == ValidatedEdgeClassification.VALIDATED_EDGE
    )


def test_score_below_45_is_rejected() -> None:
    scorer = ValidatedEdgeScorer()

    result = scorer.score(
        candidate_id="candidate_rejected",
        statistical_score=20.0,
        robustness_score=20.0,
        economic_score=20.0,
        reliability_score=20.0,
    )

    assert (
        result.classification
        == ValidatedEdgeClassification.REJECTED
    )
