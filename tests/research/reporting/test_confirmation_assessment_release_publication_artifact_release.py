import importlib

import pytest


def test_confirmation_assessment_release_publication_artifact_release_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_release"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationArtifactRelease",
    )


def test_confirmation_assessment_release_publication_artifact_release_preserves_finalization() -> None:
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_identity"
    )
    attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_attestation"
    )
    attestation_verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_attestation_verifier"
    )
    finalization_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_finalization"
    )
    release_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_release"
    )

    identity = (
        identity_module.ConfirmationAssessmentReleasePublicationArtifactPublicationIdentity(
            publication_identity="sha256:" + "1" * 64,
        )
    )

    attestation = (
        attestation_module.ConfirmationAssessmentReleasePublicationArtifactPublicationAttestation(
            publication_identity=identity,
        )
    )

    verifier = (
        attestation_verifier_module.ConfirmationAssessmentReleasePublicationArtifactPublicationAttestationVerifier(
            publication_attestation=attestation,
        )
    )

    finalization = (
        finalization_module.ConfirmationAssessmentReleasePublicationArtifactPublicationFinalization(
            publication_attestation_verifier=verifier,
        )
    )

    release = (
        release_module.ConfirmationAssessmentReleasePublicationArtifactRelease(
            finalization=finalization,
        )
    )

    assert (
        release.finalization
        .publication_attestation_verifier
        .publication_attestation
        .publication_identity
        .publication_identity
        == identity.publication_identity
    )


def test_confirmation_assessment_release_publication_artifact_release_rejects_invalid_finalization() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_release"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationArtifactRelease(
            finalization="invalid",
        )
