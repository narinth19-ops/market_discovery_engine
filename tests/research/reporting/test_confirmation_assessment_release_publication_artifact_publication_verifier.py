import importlib

import pytest


def test_confirmation_assessment_release_publication_artifact_publication_verifier_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_verifier"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationArtifactPublicationVerifier",
    )


def test_confirmation_assessment_release_publication_artifact_publication_verifier_preserves_publication() -> None:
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
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_verifier"
    )

    identity = (
        identity_module.ConfirmationAssessmentReleasePublicationArtifactIdentity(
            artifact_bridge_identity="sha256:" + "9" * 64,
        )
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

    package = (
        package_module.ConfirmationAssessmentReleasePublicationArtifactPackage(
            artifact_attestation=attestation_verifier,
        )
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

    verifier = (
        verifier_module.ConfirmationAssessmentReleasePublicationArtifactPublicationVerifier(
            publication=publication,
        )
    )

    assert (
        verifier.publication.package_verifier.package
        .artifact_attestation.attestation.artifact_identity.artifact_identity
        == identity.artifact_identity
    )


def test_confirmation_assessment_release_publication_artifact_publication_verifier_rejects_invalid_publication() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_verifier"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationArtifactPublicationVerifier(
            publication="invalid",
        )


def test_confirmation_assessment_release_publication_artifact_publication_verifier_rejects_invalid_publication_identity_chain() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_verifier"
    )

    publication_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationArtifactPublicationVerifier(
            publication=publication_module.ConfirmationAssessmentReleasePublicationArtifactPublication(
                package_verifier="invalid",
            )
        )
