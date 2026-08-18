import importlib

import pytest


def test_confirmation_assessment_release_publication_artifact_publication_finalization_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_finalization"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationArtifactPublicationFinalization",
    )


def test_confirmation_assessment_release_publication_artifact_publication_finalization_preserves_attestation_verifier() -> None:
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

    assert (
        finalization.publication_attestation_verifier
        .publication_attestation
        .publication_identity
        .publication_identity
        == identity.publication_identity
    )


def test_confirmation_assessment_release_publication_artifact_publication_finalization_rejects_invalid_verifier() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_finalization"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationArtifactPublicationFinalization(
            publication_attestation_verifier="invalid",
        )
