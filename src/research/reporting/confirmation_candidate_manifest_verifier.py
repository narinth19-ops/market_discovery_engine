from __future__ import annotations

from src.research.reporting.confirmation_candidate_manifest import (
    ConfirmationCandidateManifest,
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


def verify_confirmation_candidate_manifest(
    *,
    manifest_identity: str,
    candidate_identities: tuple[str, ...],
) -> str:
    _require_sha256(
        manifest_identity,
        "manifest_identity",
    )

    for candidate_identity in candidate_identities:
        _require_sha256(
            candidate_identity,
            "candidate_identity",
        )

    expected = ConfirmationCandidateManifest(
        candidates=candidate_identities,
    ).manifest_identity

    if manifest_identity != expected:
        raise ValueError(
            "confirmation candidate manifest identity mismatch"
        )

    return manifest_identity
