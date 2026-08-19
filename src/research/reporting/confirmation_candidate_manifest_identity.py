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


def compute_confirmation_candidate_manifest_identity(
    manifest: ConfirmationCandidateManifest,
) -> str:
    _require_sha256(
        manifest.manifest_identity,
        "manifest_identity",
    )

    return manifest.manifest_identity
