from __future__ import annotations

from src.research.reporting.confirmation_future_input_boundary import (
    compute_confirmation_future_input_identity,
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


def verify_confirmation_future_input_identity(
    *,
    identity: str,
    future_manifest_identity: str,
    source_identity: str,
) -> str:
    _require_sha256(
        identity,
        "identity",
    )

    _require_sha256(
        future_manifest_identity,
        "future_manifest_identity",
    )

    _require_sha256(
        source_identity,
        "source_identity",
    )

    expected = (
        compute_confirmation_future_input_identity(
            future_manifest_identity=(
                future_manifest_identity
            ),
            source_identity=source_identity,
        )
    )

    if identity != expected:
        raise ValueError(
            "confirmation future input identity mismatch"
        )

    return identity
