import importlib

import pytest


def test_confirmation_assessment_release_publication_release_package_release_identity_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_identity"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationReleasePackageReleaseIdentity",
    )


def test_confirmation_assessment_release_publication_release_package_release_identity_preserves_release_package_release_verifier() -> None:
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_verifier"
    )
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_identity"
    )

    verifier = object.__new__(
        verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseVerifier
    )

    identity = (
        identity_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseIdentity(
            release_package_release_verifier=verifier,
        )
    )

    assert identity.release_package_release_verifier is verifier


def test_confirmation_assessment_release_publication_release_package_release_identity_rejects_invalid_release_package_release_verifier() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_identity"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseIdentity(
            release_package_release_verifier="invalid",
        )
