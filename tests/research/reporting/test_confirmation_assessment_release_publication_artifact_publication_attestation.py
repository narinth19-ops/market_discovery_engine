import importlib

import pytest


def test_confirmation_assessment_release_publication_artifact_publication_attestation_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_attestation"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationArtifactPublicationAttestation",
    )


def test_confirmation_assessment_release_publication_artifact_publication_attestation_preserves_identity() -> None:
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_identity"
    )
    attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_attestation"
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

    assert (
        attestation.publication_identity.publication_identity
        == identity.publication_identity
    )


def test_confirmation_assessment_release_publication_artifact_publication_attestation_rejects_invalid_identity() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_attestation"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationArtifactPublicationAttestation(
            publication_identity="invalid",
        )


def test_confirmation_assessment_release_publication_artifact_publication_attestation_rejects_invalid_publication_identity_format() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_attestation"
    )

    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_identity"
    )

    with pytest.raises(ValueError):
        identity_module.ConfirmationAssessmentReleasePublicationArtifactPublicationIdentity(
            publication_identity="invalid-publication",
        )
