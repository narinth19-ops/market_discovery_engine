from __future__ import annotations

from src.research.reporting.confirmation_release_execution_bridge import (
    compute_confirmation_release_execution_bridge_identity,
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


def verify_confirmation_release_execution_bridge_identity(
    *,
    release_execution_bridge_identity: str,
    bridge_identity: str,
) -> str:

    _require_sha256(
        release_execution_bridge_identity,
        "release_execution_bridge_identity",
    )

    _require_sha256(
        bridge_identity,
        "bridge_identity",
    )

    expected = (
        compute_confirmation_release_execution_bridge_identity(
            bridge_identity=bridge_identity,
        )
    )

    if (
        release_execution_bridge_identity
        != expected
    ):
        raise ValueError(
            "confirmation release execution bridge identity mismatch"
        )

    return release_execution_bridge_identity
