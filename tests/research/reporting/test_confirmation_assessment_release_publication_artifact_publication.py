from __future__ import annotations

import importlib

import pytest


def test_confirmation_assessment_release_publication_artifact_publication_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationArtifactPublication",
    )


def test_confirmation_assessment_release_publication_artifact_publication_preserves_package_verifier() -> None:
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
    package_verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_package_verifier"
    )
    publication_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication"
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
            attestation=attestation,
        )
    )

    package = package_module.ConfirmationAssessmentReleasePublicationArtifactPackage(
        artifact_attestation=attestation_verifier,
    )

    package_verifier = (
        package_verifier_module.ConfirmationAssessmentReleasePublicationArtifactPackageVerifier(
            package=package,
        )
    )

    publication = (
        publication_module.ConfirmationAssessmentReleasePublicationArtifactPublication(
            package_verifier=package_verifier,
        )
    )

    assert (
        publication.package_verifier.package.artifact_attestation.attestation.artifact_identity.artifact_identity
        == identity.artifact_identity
    )


def test_confirmation_assessment_release_publication_artifact_publication_rejects_invalid_package_verifier() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationArtifactPublication(
            package_verifier="invalid",
        )
