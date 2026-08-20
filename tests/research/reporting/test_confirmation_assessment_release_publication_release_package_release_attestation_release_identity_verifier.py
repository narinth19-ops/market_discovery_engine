from __future__ import annotations

import importlib


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifier",
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_preserves_release_package_release_attestation_release_identity() -> None:
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity"
    )
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier"
    )

    identity = (
        identity_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentity.__new__(
            identity_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentity
        )
    )

    verifier = (
        module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifier(
            release_package_release_attestation_release_identity=identity
        )
    )

    assert (
        verifier.release_package_release_attestation_release_identity
        is identity
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_rejects_invalid_release_package_release_attestation_release_identity() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier"
    )

    try:
        module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifier(
            release_package_release_attestation_release_identity=object()
        )
    except TypeError:
        return

    raise AssertionError(
        "invalid release_package_release_attestation_release_identity must be rejected"
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_rejects_noncanonical_nested_identity() -> None:
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity"
    )
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier"
    )

    forged_identity = identity_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentity.__new__(
        identity_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentity
    )
    object.__setattr__(
        forged_identity,
        "release_package_release_attestation_release_identity",
        "sha256:" + "G" * 64,
    )

    try:
        verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifier(
            release_package_release_attestation_release_identity=forged_identity,
        )
    except ValueError:
        return

    raise AssertionError("noncanonical nested identity must be rejected")
