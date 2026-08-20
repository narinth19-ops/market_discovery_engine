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


def test_confirmation_assessment_release_publication_release_package_identity_uses_deterministic_fallback_for_noncontract_package_attribute() -> None:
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
        ==
        second.release_package_identity
    )


def test_confirmation_assessment_release_publication_release_package_identity_uses_actual_release_identity_provenance() -> None:
    attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_attestation"
    )
    attestation_verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_attestation_verifier"
    )
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_identity"
    )
    package_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package"
    )
    package_verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_verifier"
    )
    release_identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_identity"
    )

    def make_verifier(digit: str):
        release_identity = (
            release_identity_module.ConfirmationAssessmentReleasePublicationReleaseIdentity(
                release_identity="sha256:" + digit * 64,
            )
        )
        attestation = (
            attestation_module.ConfirmationAssessmentReleasePublicationReleaseAttestation(
                release_identity=release_identity,
            )
        )
        attestation_verifier = (
            attestation_verifier_module.ConfirmationAssessmentReleasePublicationReleaseAttestationVerifier(
                release_attestation=attestation,
            )
        )
        package = package_module.ConfirmationAssessmentReleasePublicationReleasePackage(
            release_attestation_verifier=attestation_verifier,
        )
        return package_verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageVerifier(
            release_package=package,
        )

    first = identity_module.ConfirmationAssessmentReleasePublicationReleasePackageIdentity(
        release_package_verifier=make_verifier("1"),
    )
    second = identity_module.ConfirmationAssessmentReleasePublicationReleasePackageIdentity(
        release_package_verifier=make_verifier("2"),
    )

    assert first.release_package_identity != second.release_package_identity
