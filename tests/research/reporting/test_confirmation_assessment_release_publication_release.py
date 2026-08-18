import importlib

import pytest


def test_confirmation_assessment_release_publication_release_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationRelease",
    )


def test_confirmation_assessment_release_publication_release_preserves_attestation_verifier() -> None:
    publication_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication"
    )
    attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_attestation"
    )
    attestation_verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_attestation_verifier"
    )
    release_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release"
    )

    publication = object.__new__(
        publication_module.ConfirmationAssessmentReleasePublication
    )

    attestation = (
        attestation_module.ConfirmationAssessmentReleasePublicationAttestation(
            publication=publication,
        )
    )

    attestation_verifier = (
        attestation_verifier_module.ConfirmationAssessmentReleasePublicationAttestationVerifier(
            publication_attestation=attestation,
        )
    )

    release = (
        release_module.ConfirmationAssessmentReleasePublicationRelease(
            attestation_verifier=attestation_verifier,
        )
    )

    assert (
        release.attestation_verifier.publication_attestation
        is attestation
    )


def test_confirmation_assessment_release_publication_release_rejects_invalid_attestation_verifier() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationRelease(
            attestation_verifier="invalid",
        )
