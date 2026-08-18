from __future__ import annotations

import importlib


MODULE = (
    "src.research.reporting."
    "confirmation_publication_authority"
)


def test_confirmation_publication_authority_module_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "ConfirmationPublicationAuthority",
    )


def test_confirmation_publication_authority_binds_publication_inputs() -> None:
    module = importlib.import_module(MODULE)

    authority = (
        module.ConfirmationPublicationAuthority(
            publication_package_identity="sha256:" + "1" * 64,
            publication_chain_identity="sha256:" + "2" * 64,
            artifact_attestation_identity="sha256:" + "3" * 64,
        )
    )

    assert authority.publication_package_identity == (
        "sha256:" + "1" * 64
    )

    assert authority.publication_chain_identity == (
        "sha256:" + "2" * 64
    )

    assert authority.artifact_attestation_identity == (
        "sha256:" + "3" * 64
    )


def test_confirmation_publication_authority_identity_is_deterministic() -> None:
    module = importlib.import_module(MODULE)

    first = module.ConfirmationPublicationAuthority(
        publication_package_identity="sha256:" + "1" * 64,
        publication_chain_identity="sha256:" + "2" * 64,
        artifact_attestation_identity="sha256:" + "3" * 64,
    )

    second = module.ConfirmationPublicationAuthority(
        publication_package_identity="sha256:" + "1" * 64,
        publication_chain_identity="sha256:" + "2" * 64,
        artifact_attestation_identity="sha256:" + "3" * 64,
    )

    assert first.authority_identity == (
        second.authority_identity
    )


def test_confirmation_publication_authority_identity_changes_when_package_changes() -> None:
    module = importlib.import_module(MODULE)

    first = module.ConfirmationPublicationAuthority(
        publication_package_identity="sha256:" + "1" * 64,
        publication_chain_identity="sha256:" + "2" * 64,
        artifact_attestation_identity="sha256:" + "3" * 64,
    )

    changed = module.ConfirmationPublicationAuthority(
        publication_package_identity="sha256:" + "9" * 64,
        publication_chain_identity="sha256:" + "2" * 64,
        artifact_attestation_identity="sha256:" + "3" * 64,
    )

    assert first.authority_identity != (
        changed.authority_identity
    )


def test_confirmation_publication_authority_identity_changes_when_attestation_changes() -> None:
    module = importlib.import_module(MODULE)

    first = module.ConfirmationPublicationAuthority(
        publication_package_identity="sha256:" + "1" * 64,
        publication_chain_identity="sha256:" + "2" * 64,
        artifact_attestation_identity="sha256:" + "3" * 64,
    )

    changed = module.ConfirmationPublicationAuthority(
        publication_package_identity="sha256:" + "1" * 64,
        publication_chain_identity="sha256:" + "2" * 64,
        artifact_attestation_identity="sha256:" + "9" * 64,
    )

    assert first.authority_identity != (
        changed.authority_identity
    )
