import importlib

import pytest


def test_confirmation_assessment_release_publication_attestation_verifier_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_attestation_verifier"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationAttestationVerifier",
    )


def test_confirmation_assessment_release_publication_attestation_verifier_preserves_attestation() -> None:
    publication_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication"
    )
    attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_attestation"
    )
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_attestation_verifier"
    )

    publication = object.__new__(
        publication_module.ConfirmationAssessmentReleasePublication
    )

    attestation = (
        attestation_module.ConfirmationAssessmentReleasePublicationAttestation(
            publication=publication,
        )
    )

    verifier = (
        verifier_module.ConfirmationAssessmentReleasePublicationAttestationVerifier(
            publication_attestation=attestation,
        )
    )

    assert verifier.publication_attestation is attestation


def test_confirmation_assessment_release_publication_attestation_verifier_rejects_invalid_attestation() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_attestation_verifier"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationAttestationVerifier(
            publication_attestation="invalid",
        )
