from __future__ import annotations

from src.research.reporting.confirmation_execution_identity import (
    compute_confirmation_execution_identity,
)


def verify_confirmation_execution_identity(
    *,
    identity: str,
    candidate_manifest_identity: str,
    execution_contract_identity: str,
    identity_contract_version: int = 1,
) -> str:
    expected = (
        compute_confirmation_execution_identity(
            candidate_manifest_identity=(
                candidate_manifest_identity
            ),
            execution_contract_identity=(
                execution_contract_identity
            ),
            identity_contract_version=(
                identity_contract_version
            ),
        )
    )

    if identity != expected:
        raise ValueError(
            "confirmation execution identity mismatch"
        )

    return identity
