from __future__ import annotations

from src.research.reporting.confirmation_execution_package import (
    ConfirmationExecutionPackage,
)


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


def verify_confirmation_execution_package_identity(
    *,
    package_identity: str,
    candidate_manifest_identity: str,
    execution_contract_identity: str,
    execution_identity: str,
    future_input_identity: str,
    execution_boundary_identity: str,
    result_identity: str,
) -> str:
    values = {
        "package_identity": package_identity,
        "candidate_manifest_identity": (
            candidate_manifest_identity
        ),
        "execution_contract_identity": (
            execution_contract_identity
        ),
        "execution_identity": execution_identity,
        "future_input_identity": future_input_identity,
        "execution_boundary_identity": (
            execution_boundary_identity
        ),
        "result_identity": result_identity,
    }

    for field_name, value in values.items():
        _require_sha256(
            value,
            field_name,
        )

    expected = ConfirmationExecutionPackage(
        candidate_manifest_identity=(
            candidate_manifest_identity
        ),
        execution_contract_identity=(
            execution_contract_identity
        ),
        execution_identity=execution_identity,
        future_input_identity=future_input_identity,
        execution_boundary_identity=(
            execution_boundary_identity
        ),
        result_identity=result_identity,
    ).package_identity

    if package_identity != expected:
        raise ValueError(
            "confirmation execution package identity mismatch"
        )

    return package_identity
