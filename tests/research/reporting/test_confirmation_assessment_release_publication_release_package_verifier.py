import importlib

import pytest


def test_confirmation_assessment_release_publication_release_package_verifier_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_verifier"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationReleasePackageVerifier",
    )


def test_confirmation_assessment_release_publication_release_package_verifier_preserves_release_package() -> None:
    package_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package"
    )
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_verifier"
    )

    release_package = object.__new__(
        package_module.ConfirmationAssessmentReleasePublicationReleasePackage
    )

    verifier = (
        verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageVerifier(
            release_package=release_package,
        )
    )

    assert verifier.release_package is release_package


def test_confirmation_assessment_release_publication_release_package_verifier_rejects_invalid_release_package() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_verifier"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationReleasePackageVerifier(
            release_package="invalid",
        )
