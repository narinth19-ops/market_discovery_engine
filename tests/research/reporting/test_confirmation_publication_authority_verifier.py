from __future__ import annotations

import importlib

import pytest


MODULE = (
    "src.research.reporting."
    "confirmation_publication_authority_verifier"
)


def test_confirmation_publication_authority_verifier_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "verify_confirmation_publication_authority_identity",
    )


def test_confirmation_publication_authority_verifier_accepts_valid_identity() -> None:
    identity_module = importlib.import_module(
        "src.research.reporting."
        "confirmation_publication_authority"
    )

    verifier_module = importlib.import_module(MODULE)

    authority = (
        identity_module.ConfirmationPublicationAuthority(
            publication_package_identity="sha256:" + "1" * 64,
            publication_chain_identity="sha256:" + "2" * 64,
            artifact_attestation_identity="sha256:" + "3" * 64,
        )
    )

    verifier_module.verify_confirmation_publication_authority_identity(
        authority_identity=authority.authority_identity,
        publication_package_identity=(
            authority.publication_package_identity
        ),
        publication_chain_identity=(
            authority.publication_chain_identity
        ),
        artifact_attestation_identity=(
            authority.artifact_attestation_identity
        ),
    )


def test_confirmation_publication_authority_verifier_rejects_identity_mutation() -> None:
    verifier_module = importlib.import_module(MODULE)

    with pytest.raises(ValueError):
        verifier_module.verify_confirmation_publication_authority_identity(
            authority_identity="sha256:" + "9" * 64,
            publication_package_identity="sha256:" + "1" * 64,
            publication_chain_identity="sha256:" + "2" * 64,
            artifact_attestation_identity="sha256:" + "3" * 64,
        )
