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


def test_confirmation_assessment_release_publication_release_package_identity_preserves_verifier() -> None:
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_verifier"
    )
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_identity"
    )

    verifier = object.__new__(
        verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageVerifier
    )

    identity = (
        identity_module.ConfirmationAssessmentReleasePublicationReleasePackageIdentity(
            release_package_verifier=verifier,
        )
    )

    assert identity.release_package_verifier is verifier


def test_confirmation_assessment_release_publication_release_package_identity_rejects_invalid_verifier() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_identity"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationReleasePackageIdentity(
            release_package_verifier="invalid",
        )


def test_confirmation_assessment_release_publication_release_package_identity_changes_on_identity_mutation() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_identity"
    )

    first = module.ConfirmationAssessmentReleasePublicationReleasePackageIdentity(
        release_package_identity="sha256:" + "1" * 64,
    )

    second = module.ConfirmationAssessmentReleasePublicationReleasePackageIdentity(
        release_package_identity="sha256:" + "2" * 64,
    )

    assert (
        first.release_package_identity
        != second.release_package_identity
    )


def test_confirmation_assessment_release_publication_release_package_identity_rejects_invalid_identity_format() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_identity"
    )

    with pytest.raises(ValueError):
        module.ConfirmationAssessmentReleasePublicationReleasePackageIdentity(
            release_package_identity="invalid",
        )


def test_confirmation_assessment_release_publication_release_package_identity_uses_release_package_provenance_chain() -> None:
    import importlib

    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_identity"
    )

    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_verifier"
    )

    class FakePackage:
        pass

    class FakeVerifier:
        pass

    verifier_a = object.__new__(
        verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageVerifier
    )

    verifier_b = object.__new__(
        verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageVerifier
    )

    object.__setattr__(
        verifier_a,
        "package",
        FakePackage(),
    )

    object.__setattr__(
        verifier_b,
        "package",
        FakePackage(),
    )

    first = (
        module.ConfirmationAssessmentReleasePublicationReleasePackageIdentity(
            release_package_verifier=verifier_a,
        )
    )

    second = (
        module.ConfirmationAssessmentReleasePublicationReleasePackageIdentity(
            release_package_verifier=verifier_b,
        )
    )

    assert (
        first.release_package_identity
        !=
        second.release_package_identity
    )
