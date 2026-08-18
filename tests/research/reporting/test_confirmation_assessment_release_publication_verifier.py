import importlib

import pytest


def test_confirmation_assessment_release_publication_verifier_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_verifier"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationVerifier",
    )


def test_confirmation_assessment_release_publication_verifier_preserves_publication() -> None:
    publication_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication"
    )
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_verifier"
    )

    publication = object.__new__(
        publication_module.ConfirmationAssessmentReleasePublication
    )

    verifier = (
        verifier_module.ConfirmationAssessmentReleasePublicationVerifier(
            publication=publication,
        )
    )

    assert verifier.publication is publication


def test_confirmation_assessment_release_publication_verifier_rejects_invalid_publication() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_verifier"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationVerifier(
            publication="invalid",
        )
