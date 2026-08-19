from __future__ import annotations

from src.research.reporting.confirmation_candidate_manifest import (
    ConfirmationCandidateManifest,
)
from src.research.reporting.confirmation_candidate_manifest_identity import (
    compute_confirmation_candidate_manifest_identity,
)


MODULE = "src.research.reporting.confirmation_candidate_manifest_identity"
def _manifest() -> ConfirmationCandidateManifest:
    return ConfirmationCandidateManifest(
        candidates=(
            "sha256:" + "1" * 64,
            "sha256:" + "2" * 64,
        ),
    )


def test_confirmation_candidate_manifest_identity_is_deterministic():
    manifest = _manifest()

    first = compute_confirmation_candidate_manifest_identity(manifest)
    second = compute_confirmation_candidate_manifest_identity(manifest)

    assert first == second
    assert first.startswith("sha256:")


def test_confirmation_candidate_manifest_identity_matches_manifest_contract():
    manifest = _manifest()

    identity = compute_confirmation_candidate_manifest_identity(manifest)

    assert identity == manifest.manifest_identity


def test_confirmation_candidate_manifest_identity_rejects_invalid_identity() -> None:
    import pytest

    module = __import__(
        MODULE,
        fromlist=[
            "compute_confirmation_candidate_manifest_identity",
        ],
    )

    class InvalidManifest:
        manifest_identity = "invalid"

    with pytest.raises(ValueError):
        module.compute_confirmation_candidate_manifest_identity(
            InvalidManifest()
        )
