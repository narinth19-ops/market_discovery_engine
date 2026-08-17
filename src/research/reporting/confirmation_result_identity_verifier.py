from __future__ import annotations

from src.research.reporting.confirmation_result_identity_boundary import (
    compute_confirmation_result_identity,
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


def verify_confirmation_result_identity(
    *,
    identity: str,
    confirmation_execution_identity: str,
    future_input_identity: str,
) -> str:
    _require_sha256(
        identity,
        "identity",
    )

    _require_sha256(
        confirmation_execution_identity,
        "confirmation_execution_identity",
    )

    _require_sha256(
        future_input_identity,
        "future_input_identity",
    )

    expected = (
        compute_confirmation_result_identity(
            confirmation_execution_identity=(
                confirmation_execution_identity
            ),
            future_input_identity=future_input_identity,
        )
    )

    if identity != expected:
        raise ValueError(
            "confirmation result identity mismatch"
        )

    return identity
