from dataclasses import fields, is_dataclass


def test_phase3_robustness_execution_handoff_carrier_exists() -> None:
    from src.research.strategy.phase3_robustness_execution_handoff import (
        Phase3RobustnessExecutionRequest,
    )

    assert is_dataclass(Phase3RobustnessExecutionRequest)
    assert (
        Phase3RobustnessExecutionRequest
        .__dataclass_params__
        .frozen
        is True
    )


def test_phase3_robustness_execution_handoff_has_exact_fields() -> None:
    from src.research.strategy.phase3_robustness_execution_handoff import (
        Phase3RobustnessExecutionRequest,
    )

    assert tuple(
        field.name
        for field in fields(Phase3RobustnessExecutionRequest)
    ) == (
        "result_identity",
        "artifact_identity",
    )


def test_phase3_robustness_execution_handoff_rejects_missing_identity() -> None:
    from src.research.strategy.phase3_robustness_execution_handoff import (
        Phase3RobustnessExecutionRequest,
    )

    try:
        Phase3RobustnessExecutionRequest(
            result_identity="",
            artifact_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "empty identities must fail"
        )
