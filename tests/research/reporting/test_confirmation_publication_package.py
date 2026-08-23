from __future__ import annotations

import importlib


MODULE = (
    "src.research.reporting."
    "confirmation_publication_package"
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


def test_confirmation_publication_package_module_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "ConfirmationPublicationPackage",
    )


def test_confirmation_publication_package_binds_publication_inputs() -> None:
    module = importlib.import_module(MODULE)

    package_class = (
        module.ConfirmationPublicationPackage
    )

    package = package_class(
        release_package_identity="sha256:" + "1" * 64,
        publication_chain_identity="sha256:" + "2" * 64,
        artifact_attestation=_artifact_attestation(),
        result_identity="sha256:" + "5" * 64,
    )

    assert package.release_package_identity == (
        "sha256:" + "1" * 64
    )
    assert package.publication_chain_identity == (
        "sha256:" + "2" * 64
    )
    assert package.artifact_attestation.artifact_identity == (
        "sha256:" + "3" * 64
    )
    assert package.artifact_attestation.result_identity == (
        "sha256:" + "5" * 64
    )
    assert package.result_identity == (
        "sha256:" + "5" * 64
    )


def test_confirmation_publication_package_identity_is_deterministic() -> None:
    module = importlib.import_module(MODULE)

    package_class = (
        module.ConfirmationPublicationPackage
    )

    first = package_class(
        release_package_identity="sha256:" + "1" * 64,
        publication_chain_identity="sha256:" + "2" * 64,
        artifact_attestation=_artifact_attestation(),
        result_identity="sha256:" + "5" * 64,
    )

    second = package_class(
        release_package_identity="sha256:" + "1" * 64,
        publication_chain_identity="sha256:" + "2" * 64,
        artifact_attestation=_artifact_attestation(),
        result_identity="sha256:" + "5" * 64,
    )

    assert first.package_identity == (
        second.package_identity
    )


def test_confirmation_publication_package_identity_changes_when_attestation_changes() -> None:
    module = importlib.import_module(MODULE)

    package_class = (
        module.ConfirmationPublicationPackage
    )

    first = package_class(
        release_package_identity="sha256:" + "1" * 64,
        publication_chain_identity="sha256:" + "2" * 64,
        artifact_attestation=_artifact_attestation(),
        result_identity="sha256:" + "5" * 64,
    )

    changed_attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_artifact_attestation"
    )

    changed_attestation = (
        changed_attestation_module.ConfirmationArtifactAttestation(
            artifact_identity="sha256:" + "9" * 64,
            publication_artifact_bridge_identity="sha256:" + "6" * 64,
            publication_chain_identity="sha256:" + "2" * 64,
            release_identity="sha256:" + "7" * 64,
            result_identity="sha256:" + "5" * 64,
        )
    )

    changed = package_class(
        release_package_identity="sha256:" + "1" * 64,
        publication_chain_identity="sha256:" + "2" * 64,
        artifact_attestation=changed_attestation,
        result_identity="sha256:" + "5" * 64,
    )

    assert first.package_identity != (
        changed.package_identity
    )


def test_confirmation_publication_package_rejects_invalid_identity() -> None:
    module = importlib.import_module(MODULE)

    import pytest

    with pytest.raises(ValueError):
        module.ConfirmationPublicationPackage(
            release_package_identity="invalid",
            publication_chain_identity="sha256:" + "2" * 64,
            artifact_attestation=_artifact_attestation(),
            result_identity="sha256:" + "5" * 64,
        )
