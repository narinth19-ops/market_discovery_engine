from src.research.strategy.phase3_robustness_execution_handoff import (
    Phase3RobustnessExecutionRequest,
)


def test_phase3_robustness_execution_handoff_verifier_exists() -> None:
    from src.research.strategy.phase3_robustness_execution_handoff_verifier import (
        verify_phase3_robustness_execution_request,
    )

    assert callable(
        verify_phase3_robustness_execution_request
    )


def test_phase3_robustness_execution_handoff_verifier_accepts_valid_request() -> None:
    from src.research.strategy.phase3_robustness_execution_handoff_verifier import (
        verify_phase3_robustness_execution_request,
    )

    request = Phase3RobustnessExecutionRequest(
        result_identity="sha256:" + "a" * 64,
        artifact_identity="sha256:" + "b" * 64,
    )

    assert (
        verify_phase3_robustness_execution_request(request)
        is True
    )


def test_phase3_robustness_execution_handoff_verifier_rejects_invalid_object() -> None:
    from src.research.strategy.phase3_robustness_execution_handoff_verifier import (
        verify_phase3_robustness_execution_request,
    )

    assert (
        verify_phase3_robustness_execution_request(
            object()
        )
        is False
    )
