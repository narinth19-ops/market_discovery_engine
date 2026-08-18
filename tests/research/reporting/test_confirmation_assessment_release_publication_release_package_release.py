import importlib

import pytest


def test_confirmation_assessment_release_publication_release_package_release_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationReleasePackageRelease",
    )


def test_confirmation_assessment_release_publication_release_package_release_preserves_release_package_attestation_verifier() -> None:
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_attestation_verifier"
    )
    release_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release"
    )

    verifier = object.__new__(
        verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageAttestationVerifier
    )

    release = (
        release_module.ConfirmationAssessmentReleasePublicationReleasePackageRelease(
            release_package_attestation_verifier=verifier,
        )
    )

    assert release.release_package_attestation_verifier is verifier


def test_confirmation_assessment_release_publication_release_package_release_rejects_invalid_release_package_attestation_verifier() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationReleasePackageRelease(
            release_package_attestation_verifier="invalid",
        )
