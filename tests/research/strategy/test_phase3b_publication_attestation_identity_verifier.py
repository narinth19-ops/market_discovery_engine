from src.research.strategy.phase3b_publication_attestation_identity import (
    compute_phase3b_publication_attestation_identity,
)
from src.research.strategy.phase3b_publication_attestation_identity_verifier import (
    verify_phase3b_publication_attestation_identity,
)


def test_verifier_accepts_exact_identity() -> None:
    upstream = "sha256:" + "a" * 64
    expected = compute_phase3b_publication_attestation_identity(
        publication_package_identity=upstream,
    )

    assert verify_phase3b_publication_attestation_identity(
        publication_package_identity=upstream,
        expected_identity=expected,
    )


def test_verifier_rejects_mutated_lineage() -> None:
    expected = compute_phase3b_publication_attestation_identity(
        publication_package_identity="sha256:" + "a" * 64,
    )

    assert not verify_phase3b_publication_attestation_identity(
        publication_package_identity="sha256:" + "b" * 64,
        expected_identity=expected,
    )


def test_verifier_rejects_malformed_expected_identity() -> None:
    assert not verify_phase3b_publication_attestation_identity(
        publication_package_identity="sha256:" + "a" * 64,
        expected_identity="invalid",
    )
