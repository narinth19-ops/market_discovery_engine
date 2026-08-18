import importlib

import pytest

MODULE = (
    "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_attestation_verifier_release_attestation_verifier_release"
)


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release_attestation_verifier_release_contract_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierAttestationVerifierReleaseAttestationVerifierRelease",
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release_attestation_verifier_release_preserves_dependency() -> None:
    dependency_module = importlib.import_module(
        "src.research.reporting."
        "confirmation_assessment_release_publication_release_package_release_attestation_"
        "release_identity_verifier_attestation_verifier_release_attestation_verifier_"
        "attestation_verifier_attestation_verifier_release_attestation_verifier_release"
    )

    module = importlib.import_module(MODULE)

    dependency = (
        dependency_module
        .ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierReleaseAttestationVerifierRelease
        .__new__(
            dependency_module
            .ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierReleaseAttestationVerifierRelease
        )
    )

    release = (
        module
        .ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierAttestationVerifierReleaseAttestationVerifierRelease(
            release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release_attestation_verifier_release=dependency
        )
    )

    assert (
        release.release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release_attestation_verifier_release
        is dependency
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release_attestation_verifier_release_rejects_invalid_dependency() -> None:
    module = importlib.import_module(MODULE)

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierAttestationVerifierReleaseAttestationVerifierRelease(
            release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release_attestation_verifier_release=object()
        )
