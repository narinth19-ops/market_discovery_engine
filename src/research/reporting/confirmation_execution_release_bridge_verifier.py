from __future__ import annotations

from src.research.reporting.confirmation_execution_release_bridge import (
    compute_confirmation_execution_release_bridge_identity,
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


def verify_confirmation_execution_release_bridge_identity(
    *,
    bridge_identity: str,
    execution_package_identity: str,
    execution_identity: str,
    result_identity: str,
    publication_result: tuple[str, ...],
    release_identity: str,
) -> str:
    values = {
        "bridge_identity": bridge_identity,
        "execution_package_identity": (
            execution_package_identity
        ),
        "execution_identity": execution_identity,
        "result_identity": result_identity,
        "release_identity": release_identity,
    }

    for field_name, value in values.items():
        _require_sha256(
            value,
            field_name,
        )

    expected = (
        compute_confirmation_execution_release_bridge_identity(
            execution_package_identity=(
                execution_package_identity
            ),
            execution_identity=execution_identity,
            result_identity=result_identity,
            publication_result=publication_result,
            release_identity=release_identity,
        )
    )

    if bridge_identity != expected:
        raise ValueError(
            "confirmation execution release bridge identity mismatch"
        )

    return bridge_identity
