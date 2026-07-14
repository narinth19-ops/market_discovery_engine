import pytest

from src.research.scoring.validated_edge_result import (
    ValidatedEdgeClassification,
    ValidatedEdgeResult,
)


def test_validated_edge_result_supports_all_classifications() -> None:
    for classification in ValidatedEdgeClassification:
        result = ValidatedEdgeResult(
            candidate_id="candidate_a",
            statistical_score=80.5,
            robustness_score=70.5,
            economic_score=60.5,
            reliability_score=90.5,
            final_score=75.0,
            classification=classification,
        )

        assert result.classification == classification


def test_validated_edge_result_is_immutable() -> None:
    result = ValidatedEdgeResult(
        candidate_id="candidate_a",
        statistical_score=80.0,
        robustness_score=70.0,
        economic_score=60.0,
        reliability_score=90.0,
        final_score=75.0,
        classification=ValidatedEdgeClassification.VALIDATED_EDGE,
    )

    with pytest.raises(
        AttributeError
    ):
        result.final_score = 100.0
