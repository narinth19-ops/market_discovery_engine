from __future__ import annotations

from dataclasses import dataclass

from src.research.provenance.canonical import (
    compute_research_run_id,
)


CONFIRMATION_EXECUTION_RESULT_ATTESTATION_CONTRACT_VERSION = 1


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



def compute_confirmation_execution_result_attestation_identity(
    *,
    execution_result_identity: str,
    execution_package_identity: str,
    execution_identity: str,
) -> str:
    for field_name, value in (
        (
            "execution_result_identity",
            execution_result_identity,
        ),
        (
            "execution_package_identity",
            execution_package_identity,
        ),
        (
            "execution_identity",
            execution_identity,
        ),
    ):
        _require_sha256(
            value,
            field_name,
        )

    return compute_research_run_id(
        {
            "confirmation_execution_result_attestation_contract_version": (
                CONFIRMATION_EXECUTION_RESULT_ATTESTATION_CONTRACT_VERSION
            ),
            "execution_result_identity": (
                execution_result_identity
            ),
            "execution_package_identity": (
                execution_package_identity
            ),
            "execution_identity": execution_identity,
        }
    )


@dataclass(frozen=True)
class ConfirmationExecutionResultAttestation:
    attestation_identity: str
    execution_result_identity: str
    execution_package_identity: str
    execution_identity: str

    def __init__(
        self,
        *,
        execution_result_identity: str,
        execution_package_identity: str,
        execution_identity: str,
    ) -> None:

        object.__setattr__(
            self,
            "execution_result_identity",
            execution_result_identity,
        )

        object.__setattr__(
            self,
            "execution_package_identity",
            execution_package_identity,
        )

        object.__setattr__(
            self,
            "execution_identity",
            execution_identity,
        )

        object.__setattr__(
            self,
            "attestation_identity",
            compute_confirmation_execution_result_attestation_identity(
                execution_result_identity=(
                    execution_result_identity
                ),
                execution_package_identity=(
                    execution_package_identity
                ),
                execution_identity=execution_identity,
            ),
        )
