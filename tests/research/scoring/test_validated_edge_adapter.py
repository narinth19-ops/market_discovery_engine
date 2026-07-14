from src.research.scoring.validated_edge_adapter import (
    ValidatedEdgeScoringAdapter,
)


def test_adapter_builds_validated_edge_score_input() -> None:
    adapter = ValidatedEdgeScoringAdapter()

    score_input = adapter.build_score_input(
        candidate_id="session=london__atr_regime=high",
        statistical_score=80.0,
        robustness_score=75.0,
        economic_score=70.0,
        reliability_score=90.0,
    )

    assert (
        score_input.candidate_id
        == "session=london__atr_regime=high"
    )

    assert score_input.statistical_score == 80.0
    assert score_input.robustness_score == 75.0
    assert score_input.economic_score == 70.0
    assert score_input.reliability_score == 90.0
