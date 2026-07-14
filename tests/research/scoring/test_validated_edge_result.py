from src.research.scoring.validated_edge_result import (
    ValidatedEdgeClassification,
    ValidatedEdgeResult,
)


def test_validated_edge_result_contract() -> None:
    result = ValidatedEdgeResult(
        candidate_id="session=london__atr_regime=high",
        statistical_score=80.0,
        robustness_score=75.0,
        economic_score=70.0,
        reliability_score=90.0,
        final_score=79.0,
        classification=ValidatedEdgeClassification.VALIDATED_EDGE,
    )

    assert result.candidate_id == (
        "session=london__atr_regime=high"
    )

    assert result.statistical_score == 80.0
    assert result.robustness_score == 75.0
    assert result.economic_score == 70.0
    assert result.reliability_score == 90.0

    assert result.final_score == 79.0

    assert (
        result.classification
        == ValidatedEdgeClassification.VALIDATED_EDGE
    )
