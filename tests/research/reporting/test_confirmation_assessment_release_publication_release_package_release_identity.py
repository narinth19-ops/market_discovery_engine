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


def test_confirmation_assessment_release_publication_release_package_release_identity_changes_on_identity_mutation() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_identity"
    )

    first = module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseIdentity(
        release_package_release_identity="sha256:" + "1" * 64,
    )

    second = module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseIdentity(
        release_package_release_identity="sha256:" + "2" * 64,
    )

    assert (
        first.release_package_release_identity
        != second.release_package_release_identity
    )


def test_confirmation_assessment_release_publication_release_package_release_identity_rejects_invalid_identity_format() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_identity"
    )

    with pytest.raises(ValueError):
        module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseIdentity(
            release_package_release_identity="invalid",
        )
