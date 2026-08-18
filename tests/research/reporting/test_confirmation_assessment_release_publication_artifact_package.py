from __future__ import annotations

import importlib

import pytest


def test_confirmation_assessment_release_publication_artifact_package_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_package"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationArtifactPackage",
    )


def test_confirmation_assessment_release_publication_artifact_package_preserves_attestation() -> None:
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_identity"
    )
    attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_attestation"
    )
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_attestation_verifier"
    )
    package_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_package"
    )

    artifact_identity = (
        identity_module.ConfirmationAssessmentReleasePublicationArtifactIdentity(
            artifact_bridge_identity="sha256:" + "9" * 64,
        )
    )

    attestation = (
        attestation_module.ConfirmationAssessmentReleasePublicationArtifactAttestation(
            artifact_identity=artifact_identity,
        )
    )

    verifier = (
        verifier_module.ConfirmationAssessmentReleasePublicationArtifactAttestationVerifier(
            attestation=attestation,
        )
    )

    package = (
        package_module.ConfirmationAssessmentReleasePublicationArtifactPackage(
            artifact_attestation=verifier,
        )
    )

    assert (
        package.artifact_attestation.attestation.artifact_identity.artifact_identity
        == artifact_identity.artifact_identity
    )


def test_confirmation_assessment_release_publication_artifact_package_rejects_invalid_verifier() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_package"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationArtifactPackage(
            artifact_attestation="invalid",
        )
