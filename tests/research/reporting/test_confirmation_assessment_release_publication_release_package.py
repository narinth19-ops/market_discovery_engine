import importlib

import pytest


def test_confirmation_assessment_release_publication_release_package_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationReleasePackage",
    )


def test_confirmation_assessment_release_publication_release_package_preserves_release_attestation_verifier() -> None:
    attestation_verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_attestation_verifier"
    )
    package_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package"
    )

    release_attestation_verifier = object.__new__(
        attestation_verifier_module.ConfirmationAssessmentReleasePublicationReleaseAttestationVerifier
    )

    package = (
        package_module.ConfirmationAssessmentReleasePublicationReleasePackage(
            release_attestation_verifier=release_attestation_verifier,
        )
    )

    assert (
        package.release_attestation_verifier
        is release_attestation_verifier
    )


def test_confirmation_assessment_release_publication_release_package_rejects_invalid_release_attestation_verifier() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationReleasePackage(
            release_attestation_verifier="invalid",
        )
