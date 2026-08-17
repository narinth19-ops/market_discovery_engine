from __future__ import annotations

from src.research.reporting.confirmation_execution_contract import (
    ConfirmationExecutionContract,
)

from src.research.reporting.confirmation_execution_identity import (
    compute_confirmation_execution_identity,
)

from src.research.reporting.confirmation_future_input_boundary import (
    compute_confirmation_future_input_identity,
)

from src.research.reporting.confirmation_result_identity_boundary import (
    compute_confirmation_result_identity,
)

from src.research.analysis.confirmation_assessment import (
    ConfirmationAssessmentRecord,
    compute_confirmation_assessment_identity,
)


def test_confirmation_identity_chain_topology() -> None:
    future_input_identity = (
        compute_confirmation_future_input_identity(
            future_manifest_identity="sha256:" + "1" * 64,
            source_identity="sha256:" + "2" * 64,
        )
    )

    contract = ConfirmationExecutionContract(
        manifest_identity="sha256:" + "3" * 64,
    )

    execution_identity = (
        compute_confirmation_execution_identity(
            candidate_manifest_identity=(
                "sha256:" + "3" * 64
            ),
            execution_contract_identity=(
                contract.contract_identity
            ),
        )
    )

    result_identity = (
        compute_confirmation_result_identity(
            confirmation_execution_identity=(
                execution_identity
            ),
            future_input_identity=(
                future_input_identity
            ),
        )
    )

    assessment_identity = (
        compute_confirmation_assessment_identity(
            candidate_identity="sha256:" + "4" * 64,
            confirmation_result_identity=(
                result_identity
            ),
            confirmation_execution_identity=(
                execution_identity
            ),
            future_input_identity=(
                future_input_identity
            ),
            disposition="CONFIRMED",
        )
    )

    record = ConfirmationAssessmentRecord(
        candidate_identity="sha256:" + "4" * 64,
        confirmation_result_identity=result_identity,
        confirmation_execution_identity=execution_identity,
        future_input_identity=future_input_identity,
        disposition="CONFIRMED",
        assessment_identity=assessment_identity,
    )

    assert record.assessment_identity == assessment_identity
