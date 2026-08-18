from __future__ import annotations

from src.research.reporting.confirmation_execution_result_attestation import (
    compute_confirmation_execution_result_attestation_identity,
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


def verify_confirmation_execution_result_attestation_identity(
    *,
    attestation_identity: str,
    execution_result_identity: str,
    execution_package_identity: str,
    execution_identity: str,
) -> str:

    values = {
        "attestation_identity": attestation_identity,
        "execution_result_identity": execution_result_identity,
        "execution_package_identity": execution_package_identity,
        "execution_identity": execution_identity,
    }

    for field_name, value in values.items():
        _require_sha256(
            value,
            field_name,
        )

    expected = (
        compute_confirmation_execution_result_attestation_identity(
            execution_result_identity=(
                execution_result_identity
            ),
            execution_package_identity=(
                execution_package_identity
            ),
            execution_identity=execution_identity,
        )
    )

    if attestation_identity != expected:
        raise ValueError(
            "confirmation execution result attestation identity mismatch"
        )

    return attestation_identity
