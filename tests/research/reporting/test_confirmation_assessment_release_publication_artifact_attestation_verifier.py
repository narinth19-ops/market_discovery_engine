from __future__ import annotations

import importlib

import pytest


def test_confirmation_assessment_release_publication_artifact_attestation_verifier_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_attestation_verifier"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationArtifactAttestationVerifier",
    )


def test_confirmation_assessment_release_publication_artifact_attestation_verifier_preserves_attestation() -> None:
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_identity"
    )
    attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_attestation"
    )
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_attestation_verifier"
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

    assert (
        verifier.attestation.artifact_identity.artifact_identity
        == artifact_identity.artifact_identity
    )


def test_confirmation_assessment_release_publication_artifact_attestation_verifier_rejects_invalid_attestation() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_attestation_verifier"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationArtifactAttestationVerifier(
            attestation="invalid",
        )
