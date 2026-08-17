from src.research.reporting.confirmation_candidate_manifest import (
    ConfirmationCandidateManifest,
)


def test_manifest_supports_multiple_candidates() -> None:
    candidates = (
        "sha256:" + "a" * 64,
        "sha256:" + "b" * 64,
    )

    manifest = ConfirmationCandidateManifest(
        candidates=candidates,
    )

    assert manifest.count == 2
    assert manifest.candidates is candidates


def test_manifest_identity_is_deterministic() -> None:
    candidates = (
        "sha256:" + "a" * 64,
        "sha256:" + "b" * 64,
    )

    first = ConfirmationCandidateManifest(
        candidates=candidates,
    )

    second = ConfirmationCandidateManifest(
        candidates=candidates,
    )

    assert (
        first.manifest_identity
        ==
        second.manifest_identity
    )


def test_manifest_identity_is_order_independent() -> None:
    first = ConfirmationCandidateManifest(
        candidates=(
            "sha256:" + "a" * 64,
            "sha256:" + "b" * 64,
        )
    )

    second = ConfirmationCandidateManifest(
        candidates=(
            "sha256:" + "b" * 64,
            "sha256:" + "a" * 64,
        )
    )

    assert (
        first.manifest_identity
        ==
        second.manifest_identity
    )


def test_manifest_rejects_invalid_candidate_identity() -> None:
    import pytest

    with pytest.raises(ValueError):
        ConfirmationCandidateManifest(
            candidates=("invalid",)
        )
