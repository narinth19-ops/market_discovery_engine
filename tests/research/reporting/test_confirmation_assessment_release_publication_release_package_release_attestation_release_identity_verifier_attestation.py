from __future__ import annotations

import importlib


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestation",
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_preserves_release_package_release_attestation_release_identity_verifier() -> None:
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier"
    )
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation"
    )

    verifier = verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifier.__new__(
        verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifier
    )

    attestation = (
        module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestation(
            release_package_release_attestation_release_identity_verifier=verifier
        )
    )

    assert (
        attestation.release_package_release_attestation_release_identity_verifier
        is verifier
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_rejects_invalid_release_package_release_attestation_release_identity_verifier() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation"
    )

    try:
        module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestation(
            release_package_release_attestation_release_identity_verifier=object()
        )
    except TypeError:
        return

    raise AssertionError(
        "invalid release_package_release_attestation_release_identity_verifier must be rejected"
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_rejects_forged_nested_identity() -> None:
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity"
    )
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier"
    )
    attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation"
    )

    forged_identity = identity_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentity.__new__(
        identity_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentity
    )
    object.__setattr__(
        forged_identity,
        "release_package_release_attestation_release_identity",
        "not-a-sha256-identity",
    )
    forged_verifier = verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifier.__new__(
        verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifier
    )
    object.__setattr__(
        forged_verifier,
        "release_package_release_attestation_release_identity",
        forged_identity,
    )

    try:
        attestation_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestation(
            release_package_release_attestation_release_identity_verifier=forged_verifier,
        )
    except ValueError:
        return

    raise AssertionError("forged nested identity must be rejected")
