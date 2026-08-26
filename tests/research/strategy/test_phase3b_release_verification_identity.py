from src.research.strategy.phase3b_release_verification_identity import (
    compute_phase3b_release_verification_identity,
)


def test_identity_is_deterministic() -> None:
    upstream = "sha256:" + "a" * 64

    first = compute_phase3b_release_verification_identity(
        publication_attestation_identity=upstream,
    )
    second = compute_phase3b_release_verification_identity(
        publication_attestation_identity=upstream,
    )

    assert first == second
    assert first.startswith("sha256:")
    assert len(first) == 71


def test_identity_changes_with_upstream_lineage() -> None:
    first = compute_phase3b_release_verification_identity(
        publication_attestation_identity="sha256:" + "a" * 64,
    )
    second = compute_phase3b_release_verification_identity(
        publication_attestation_identity="sha256:" + "b" * 64,
    )

    assert first != second
