import importlib

import pytest


def test_confirmation_assessment_release_publication_attestation_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_attestation"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationAttestation",
    )


def test_confirmation_assessment_release_publication_attestation_preserves_publication_identity() -> None:
    publication_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication"
    )
    attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_attestation"
    )

    publication = object.__new__(
        publication_module.ConfirmationAssessmentReleasePublication
    )

    attestation = (
        attestation_module.ConfirmationAssessmentReleasePublicationAttestation(
            publication=publication,
        )
    )

    assert attestation.publication is publication


def test_confirmation_assessment_release_publication_attestation_rejects_invalid_publication() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_attestation"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationAttestation(
            publication="invalid",
        )
