from __future__ import annotations

import importlib

import pytest


MODULE = (
    "src.research.reporting."
    "confirmation_publication_package_verifier"
)



def _artifact_attestation():
    module = importlib.import_module(
        "src.research.reporting.confirmation_artifact_attestation"
    )

    return module.ConfirmationArtifactAttestation(
        artifact_identity="sha256:" + "3" * 64,
        publication_artifact_bridge_identity="sha256:" + "6" * 64,
        publication_chain_identity="sha256:" + "2" * 64,
        release_identity="sha256:" + "7" * 64,
        result_identity="sha256:" + "5" * 64,
    )


def test_confirmation_publication_package_verifier_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "verify_confirmation_publication_package_identity",
    )


def test_confirmation_publication_package_verifier_accepts_valid_identity() -> None:
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_publication_package"
    )

    verifier_module = importlib.import_module(MODULE)

    package = (
        identity_module.ConfirmationPublicationPackage(
            release_package_identity="sha256:" + "1" * 64,
            publication_chain_identity="sha256:" + "2" * 64,
            artifact_attestation=_artifact_attestation(),
            result_identity="sha256:" + "5" * 64,
        )
    )

    verifier_module.verify_confirmation_publication_package_identity(
        package
    )


def test_confirmation_publication_package_verifier_rejects_identity_mutation() -> None:
    verifier_module = importlib.import_module(MODULE)

    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_publication_package"
    )

    package = (
        identity_module.ConfirmationPublicationPackage(
            release_package_identity="sha256:" + "1" * 64,
            publication_chain_identity="sha256:" + "2" * 64,
            artifact_attestation=_artifact_attestation(),
            result_identity="sha256:" + "5" * 64,
        )
    )

    mutated = object.__new__(
        identity_module.ConfirmationPublicationPackage
    )

    object.__setattr__(
        mutated,
        "release_package_identity",
        package.release_package_identity,
    )

    object.__setattr__(
        mutated,
        "publication_chain_identity",
        package.publication_chain_identity,
    )

    object.__setattr__(
        mutated,
        "artifact_attestation",
        package.artifact_attestation,
    )

    object.__setattr__(
        mutated,
        "result_identity",
        package.result_identity,
    )

    object.__setattr__(
        mutated,
        "package_identity",
        "sha256:" + "9" * 64,
    )


    with pytest.raises(ValueError):
        verifier_module.verify_confirmation_publication_package_identity(
            mutated
        )
