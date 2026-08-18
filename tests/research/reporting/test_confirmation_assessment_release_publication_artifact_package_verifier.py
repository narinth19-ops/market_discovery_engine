from __future__ import annotations

import importlib

import pytest


def test_confirmation_assessment_release_publication_artifact_package_verifier_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_package_verifier"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationArtifactPackageVerifier",
    )


def test_confirmation_assessment_release_publication_artifact_package_verifier_preserves_package() -> None:
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_identity"
    )
    attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_attestation"
    )
    attestation_verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_attestation_verifier"
    )
    package_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_package"
    )
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_package_verifier"
    )

    identity = identity_module.ConfirmationAssessmentReleasePublicationArtifactIdentity(
        artifact_bridge_identity="sha256:" + "9" * 64,
    )

    attestation = (
        attestation_module.ConfirmationAssessmentReleasePublicationArtifactAttestation(
            artifact_identity=identity,
        )
    )

    attestation_verifier = (
        attestation_verifier_module.ConfirmationAssessmentReleasePublicationArtifactAttestationVerifier(
            artifact_identity=attestation,
        )
    )

    package = package_module.ConfirmationAssessmentReleasePublicationArtifactPackage(
        artifact_attestation=attestation_verifier,
    )

    verifier = (
        verifier_module.ConfirmationAssessmentReleasePublicationArtifactPackageVerifier(
            package=package,
        )
    )

    assert (
        verifier.package.artifact_attestation.attestation.artifact_identity.artifact_identity
        == identity.artifact_identity
    )


def test_confirmation_assessment_release_publication_artifact_package_verifier_rejects_invalid_package() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_package_verifier"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationArtifactPackageVerifier(
            package="invalid",
        )
