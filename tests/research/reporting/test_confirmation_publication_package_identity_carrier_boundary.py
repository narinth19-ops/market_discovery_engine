from __future__ import annotations

import importlib

import pytest


def test_confirmation_publication_package_rejects_loose_artifact_identity() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_publication_package"
    )

    with pytest.raises(TypeError):
        module.ConfirmationPublicationPackage(
            release_package_identity="sha256:" + "1" * 64,
            publication_chain_identity="sha256:" + "2" * 64,
            artifact_identity="sha256:" + "3" * 64,
            attestation_identity="sha256:" + "4" * 64,
            result_identity="sha256:" + "5" * 64,
        )


def test_confirmation_publication_package_rejects_loose_attestation_identity() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_publication_package"
    )

    with pytest.raises(TypeError):
        module.ConfirmationPublicationPackage(
            release_package_identity="sha256:" + "1" * 64,
            publication_chain_identity="sha256:" + "2" * 64,
            artifact_identity="sha256:" + "3" * 64,
            attestation_identity="sha256:" + "4" * 64,
            result_identity="sha256:" + "5" * 64,
        )
