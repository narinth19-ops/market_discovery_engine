import importlib
import pytest


MODULE = (
    "src.research.reporting."
    "confirmation_assessment_release_publication_release_package_release_attestation_"
    "release_identity_verifier_attestation_verifier_release_attestation_verifier_"
    "attestation_verifier_release_attestation"
)


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release_attestation_contract_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierReleaseAttestation",
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release_attestation_preserves_dependency() -> None:
    dependency_module = importlib.import_module(
        "src.research.reporting."
        "confirmation_assessment_release_publication_release_package_release_attestation_"
        "release_identity_verifier_attestation_verifier_release_attestation_verifier_"
        "attestation_verifier_release"
    )

    module = importlib.import_module(MODULE)

    dependency = (
        dependency_module
        .ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierRelease
        .__new__(
            dependency_module
            .ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierRelease
        )
    )

    attestation = (
        module
        .ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierReleaseAttestation(
            release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release=dependency
        )
    )

    assert (
        attestation
        .release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release
        is dependency
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release_attestation_rejects_invalid_dependency() -> None:
    module = importlib.import_module(MODULE)

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierReleaseAttestation(
            release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release_attestation=object()
        )
