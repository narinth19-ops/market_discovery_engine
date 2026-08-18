import importlib

import pytest


def test_confirmation_assessment_release_publication_release_package_identity_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_identity"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationReleasePackageIdentity",
    )


def test_confirmation_assessment_release_publication_release_package_identity_preserves_release_package_verifier() -> None:
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_verifier"
    )
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_identity"
    )

    release_package_verifier = object.__new__(
        verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageVerifier
    )

    identity = (
        identity_module.ConfirmationAssessmentReleasePublicationReleasePackageIdentity(
            release_package_verifier=release_package_verifier,
        )
    )

    assert (
        identity.release_package_verifier
        is release_package_verifier
    )


def test_confirmation_assessment_release_publication_release_package_identity_rejects_invalid_release_package_verifier() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_identity"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationReleasePackageIdentity(
            release_package_verifier="invalid",
        )
