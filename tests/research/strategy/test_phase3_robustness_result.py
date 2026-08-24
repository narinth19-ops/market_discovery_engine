from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase3_robustness_result_carrier_exists_as_frozen_dataclass() -> None:
    from src.research.strategy.phase3_robustness_result import (
        Phase3RobustnessResult,
    )

    assert is_dataclass(Phase3RobustnessResult)
    assert Phase3RobustnessResult.__dataclass_params__.frozen is True


def test_phase3_robustness_result_does_not_own_execution_or_filesystem_state() -> None:
    from src.research.strategy.phase3_robustness_result import (
        Phase3RobustnessResult,
    )

    names = {field.name for field in fields(Phase3RobustnessResult)}

    forbidden = {
        "trades",
        "paths",
        "output_path",
        "artifact_path",
        "staging_dir",
        "results",
    }

    assert names.isdisjoint(forbidden)


def test_phase3_robustness_result_has_identity_boundary() -> None:
    from src.research.strategy.phase3_robustness_result import (
        Phase3RobustnessResult,
    )

    names = {field.name for field in fields(Phase3RobustnessResult)}

    assert "result_identity" in names


def test_phase3_robustness_result_identity_is_deterministic() -> None:
    from src.research.strategy.phase3_robustness_result import (
        Phase3RobustnessResult,
    )

    first = Phase3RobustnessResult(
        contract_version=1,
        robustness_classification="R1",
    )

    second = Phase3RobustnessResult(
        contract_version=1,
        robustness_classification="R1",
    )

    assert first.result_identity == second.result_identity


def test_phase3_robustness_result_identity_changes_with_semantic_change() -> None:
    from src.research.strategy.phase3_robustness_result import (
        Phase3RobustnessResult,
    )

    first = Phase3RobustnessResult(
        contract_version=1,
        robustness_classification="R1",
    )

    second = Phase3RobustnessResult(
        contract_version=1,
        robustness_classification="R2",
    )

    assert first.result_identity != second.result_identity
