import importlib

import pytest


def test_confirmation_assessment_release_publication_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublication",
    )


def test_confirmation_assessment_release_publication_preserves_artifact_release() -> None:
    artifact_release_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_release"
    )
    publication_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication"
    )

    artifact_release = object.__new__(
        artifact_release_module.ConfirmationAssessmentReleasePublicationArtifactRelease
    )

    publication = (
        publication_module.ConfirmationAssessmentReleasePublication(
            artifact_release=artifact_release,
        )
    )

    assert (
        publication.artifact_release
        is artifact_release
    )


def test_confirmation_assessment_release_publication_rejects_invalid_artifact_release() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublication(
            artifact_release="invalid",
        )
