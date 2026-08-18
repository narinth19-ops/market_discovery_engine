import importlib

import pytest


def test_confirmation_assessment_release_publication_release_package_release_verifier_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_verifier"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationReleasePackageReleaseVerifier",
    )


def test_confirmation_assessment_release_publication_release_package_release_verifier_preserves_release_package_release() -> None:
    release_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release"
    )
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_verifier"
    )

    release = object.__new__(
        release_module.ConfirmationAssessmentReleasePublicationReleasePackageRelease
    )

    verifier = (
        verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseVerifier(
            release_package_release=release,
        )
    )

    assert verifier.release_package_release is release


def test_confirmation_assessment_release_publication_release_package_release_verifier_rejects_invalid_release_package_release() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_verifier"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseVerifier(
            release_package_release="invalid",
        )
