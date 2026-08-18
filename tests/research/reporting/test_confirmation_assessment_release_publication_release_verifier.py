import importlib

import pytest


def test_confirmation_assessment_release_publication_release_verifier_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_verifier"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationReleaseVerifier",
    )


def test_confirmation_assessment_release_publication_release_verifier_preserves_release() -> None:
    publication_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release"
    )
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_verifier"
    )

    release = object.__new__(
        publication_module.ConfirmationAssessmentReleasePublicationRelease
    )

    verifier = (
        verifier_module.ConfirmationAssessmentReleasePublicationReleaseVerifier(
            release=release,
        )
    )

    assert verifier.release is release


def test_confirmation_assessment_release_publication_release_verifier_rejects_invalid_release() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_verifier"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationReleaseVerifier(
            release="invalid",
        )
