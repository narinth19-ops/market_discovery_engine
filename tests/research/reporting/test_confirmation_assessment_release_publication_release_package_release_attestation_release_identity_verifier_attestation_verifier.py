from __future__ import annotations

import importlib


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifier",
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_preserves_release_package_release_attestation_release_identity_verifier_attestation() -> None:
    attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation"
    )
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier"
    )

    identity_verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier"
    )

    attestation = (
        attestation_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestation(
            release_package_release_attestation_release_identity_verifier=(
                identity_verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifier.__new__(
                    identity_verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifier
                )
            )
        )
    )

    verifier = (
        module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifier(
            release_package_release_attestation_release_identity_verifier_attestation=attestation
        )
    )

    assert (
        verifier.release_package_release_attestation_release_identity_verifier_attestation
        is attestation
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_rejects_invalid_release_package_release_attestation_release_identity_verifier_attestation() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier"
    )

    try:
        module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifier(
            release_package_release_attestation_release_identity_verifier_attestation=object()
        )
    except TypeError:
        return

    raise AssertionError(
        "invalid release_package_release_attestation_release_identity_verifier_attestation must be rejected"
    )
