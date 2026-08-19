from __future__ import annotations

from dataclasses import dataclass

from src.research.provenance.canonical import (
    compute_research_run_id,
)

from src.research.reporting.confirmation_result_identity_boundary import (
    compute_confirmation_result_identity,
)


CONFIRMATION_EXECUTION_RUNTIME_VERSION = 1


def _require_sha256(
    value: str,
    field_name: str,
) -> None:
    if not isinstance(value, str):
        raise ValueError(
            f"{field_name} must be sha256 identity"
        )

    digest = value.removeprefix("sha256:")

    if (
        not value.startswith("sha256:")
        or len(digest) != 64
        or any(
            character not in "0123456789abcdef"
            for character in digest
        )
    ):
        raise ValueError(
            f"{field_name} must be sha256:<64 lowercase hex>"
        )



@dataclass(frozen=True)
class ConfirmationExecutionResult:
    execution_identity: str
    result_identity: str
    candidate_manifest_identity: str
    execution_contract_identity: str
    future_input_identity: str


class ConfirmationExecutionRuntime:
    def execute(
        self,
        *,
        candidate_manifest_identity: str,
        execution_contract_identity: str,
        future_input_identity: str,
    ) -> ConfirmationExecutionResult:

        for field_name, value in (
            (
                "candidate_manifest_identity",
                candidate_manifest_identity,
            ),
            (
                "execution_contract_identity",
                execution_contract_identity,
            ),
            (
                "future_input_identity",
                future_input_identity,
            ),
        ):
            _require_sha256(
                value,
                field_name,
            )

        execution_identity = compute_research_run_id(
            {
                "confirmation_execution_runtime_version": (
                    CONFIRMATION_EXECUTION_RUNTIME_VERSION
                ),
                "candidate_manifest_identity": (
                    candidate_manifest_identity
                ),
                "execution_contract_identity": (
                    execution_contract_identity
                ),
                "future_input_identity": (
                    future_input_identity
                ),
            }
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

        return ConfirmationExecutionResult(
            execution_identity=execution_identity,
            result_identity=result_identity,
            candidate_manifest_identity=(
                candidate_manifest_identity
            ),
            execution_contract_identity=(
                execution_contract_identity
            ),
            future_input_identity=(
                future_input_identity
            ),
        )
