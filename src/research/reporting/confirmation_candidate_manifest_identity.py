from __future__ import annotations

from src.research.reporting.confirmation_candidate_manifest import (
    ConfirmationCandidateManifest,
)


def compute_confirmation_candidate_manifest_identity(
    manifest: ConfirmationCandidateManifest,
) -> str:
    return manifest.manifest_identity
