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


def test_confirmation_assessment_release_publication_release_package_release_identity_uses_deterministic_fallback_for_incomplete_release() -> None:
    import importlib

    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_identity"
    )

    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_verifier"
    )

    class FakeRelease:
        pass

    verifier_a = object.__new__(
        verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseVerifier
    )

    verifier_b = object.__new__(
        verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseVerifier
    )

    object.__setattr__(
        verifier_a,
        "release_package_release",
        FakeRelease(),
    )

    object.__setattr__(
        verifier_b,
        "release_package_release",
        FakeRelease(),
    )

    first = (
        module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseIdentity(
            release_package_release_verifier=verifier_a,
        )
    )

    second = (
        module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseIdentity(
            release_package_release_verifier=verifier_b,
        )
    )

    assert (
        first.release_package_release_identity
        ==
        second.release_package_release_identity
    )


def test_confirmation_assessment_release_publication_release_package_release_identity_is_stable_for_equivalent_package_identity_provenance() -> None:
    attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_attestation"
    )
    attestation_verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_attestation_verifier"
    )
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_identity"
    )
    release_identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_identity"
    )
    release_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release"
    )
    release_verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_verifier"
    )

    def make_verifier(digit: str):
        package_identity = identity_module.ConfirmationAssessmentReleasePublicationReleasePackageIdentity(
            release_package_identity="sha256:" + digit * 64,
        )
        attestation = attestation_module.ConfirmationAssessmentReleasePublicationReleasePackageAttestation(
            release_package_identity=package_identity,
        )
        attestation_verifier = (
            attestation_verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageAttestationVerifier(
                release_package_attestation=attestation,
            )
        )
        release = release_module.ConfirmationAssessmentReleasePublicationReleasePackageRelease(
            release_package_attestation_verifier=attestation_verifier,
        )
        return release_verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseVerifier(
            release_package_release=release,
        )

    first = release_identity_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseIdentity(
        release_package_release_verifier=make_verifier("1"),
    )
    second = release_identity_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseIdentity(
        release_package_release_verifier=make_verifier("1"),
    )
    changed = release_identity_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseIdentity(
        release_package_release_verifier=make_verifier("2"),
    )

    assert (
        first.release_package_release_identity
        == second.release_package_release_identity
    )
    assert (
        first.release_package_release_identity
        != changed.release_package_release_identity
    )
