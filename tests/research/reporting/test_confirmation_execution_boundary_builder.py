from __future__ import annotations

import pytest


def test_confirmation_execution_boundary_builder_exists() -> None:
    from src.research.reporting.confirmation_execution_boundary_builder import (
        ConfirmationExecutionBoundaryBuilder,
    )

    assert ConfirmationExecutionBoundaryBuilder is not None


def test_confirmation_execution_boundary_builder_rejects_invalid_result() -> None:
    from src.research.reporting.confirmation_execution_boundary_builder import (
        ConfirmationExecutionBoundaryBuilder,
    )

    builder = ConfirmationExecutionBoundaryBuilder()

    with pytest.raises(TypeError):
        builder.build(
            result=object(),
        )


def test_confirmation_execution_boundary_builder_builds_boundary() -> None:
    from src.research.reporting.confirmation_execution_boundary_builder import (
        ConfirmationExecutionBoundaryBuilder,
    )
    from src.research.reporting.confirmation_execution_boundary import (
        ConfirmationExecutionBoundary,
    )
    from src.research.reporting.confirmation_execution_runtime import (
        ConfirmationExecutionResult,
    )

    result = ConfirmationExecutionResult(
        execution_identity="sha256:" + "1" * 64,
        result_identity="sha256:" + "2" * 64,
        candidate_manifest_identity="sha256:" + "3" * 64,
        execution_contract_identity="sha256:" + "4" * 64,
        future_input_identity="sha256:" + "5" * 64,
    )

    boundary = ConfirmationExecutionBoundaryBuilder().build(
        result=result,
    )

    assert isinstance(
        boundary,
        ConfirmationExecutionBoundary,
    )

    assert (
        boundary.result_identity
        == result.result_identity
    )
