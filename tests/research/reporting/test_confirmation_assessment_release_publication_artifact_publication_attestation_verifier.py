import importlib

import pytest


def test_confirmation_assessment_release_publication_artifact_publication_attestation_verifier_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_attestation_verifier"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationArtifactPublicationAttestationVerifier",
    )


def test_confirmation_assessment_release_publication_artifact_publication_attestation_verifier_preserves_attestation() -> None:
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_identity"
    )
    attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_attestation"
    )
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_attestation_verifier"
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
        verifier_module.ConfirmationAssessmentReleasePublicationArtifactPublicationAttestationVerifier(
            publication_attestation=attestation,
        )
    )

    assert (
        verifier.publication_attestation.publication_identity.publication_identity
        == identity.publication_identity
    )


def test_confirmation_assessment_release_publication_artifact_publication_attestation_verifier_rejects_invalid_attestation() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_attestation_verifier"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationArtifactPublicationAttestationVerifier(
            publication_attestation="invalid",
        )


def test_confirmation_assessment_release_publication_artifact_publication_attestation_verifier_rejects_invalid_attestation_identity_format() -> None:
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_identity"
    )

    with pytest.raises(ValueError):
        identity_module.ConfirmationAssessmentReleasePublicationArtifactPublicationIdentity(
            publication_identity="invalid",
        )
