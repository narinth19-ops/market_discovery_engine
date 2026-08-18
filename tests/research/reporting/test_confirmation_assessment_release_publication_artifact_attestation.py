from __future__ import annotations

import importlib

import pytest


def test_confirmation_assessment_release_publication_artifact_attestation_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_attestation"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationArtifactAttestation",
    )


def test_confirmation_assessment_release_publication_artifact_attestation_preserves_identity() -> None:
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_identity"
    )
    attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_attestation"
    )

    artifact_identity = identity_module.ConfirmationAssessmentReleasePublicationArtifactIdentity(
        artifact_bridge_identity="sha256:" + "9" * 64,
    )

    attestation = (
        attestation_module.ConfirmationAssessmentReleasePublicationArtifactAttestation(
            artifact_identity=artifact_identity,
        )
    )

    assert (
        attestation.artifact_identity.artifact_identity
        == artifact_identity.artifact_identity
    )


def test_confirmation_assessment_release_publication_artifact_attestation_rejects_invalid_identity() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_attestation"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationArtifactAttestation(
            artifact_identity="invalid",
        )
