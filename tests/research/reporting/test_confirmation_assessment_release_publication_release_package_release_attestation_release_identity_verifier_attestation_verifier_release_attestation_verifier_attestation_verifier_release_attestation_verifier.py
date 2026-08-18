import importlib
import pytest


MODULE = (
    "src.research.reporting."
    "confirmation_assessment_release_publication_release_package_release_attestation_"
    "release_identity_verifier_attestation_verifier_release_attestation_verifier_"
    "attestation_verifier_release_attestation_verifier"
)


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release_attestation_verifier_contract_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierReleaseAttestationVerifier",
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release_attestation_verifier_preserves_dependency() -> None:
    dependency_module = importlib.import_module(
        "src.research.reporting."
        "confirmation_assessment_release_publication_release_package_release_attestation_"
        "release_identity_verifier_attestation_verifier_release_attestation_verifier_"
        "attestation_verifier_release_attestation_verifier"
    )

    module = importlib.import_module(MODULE)

    dependency = (
        dependency_module
        .ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierReleaseAttestation
        .__new__(
            dependency_module
            .ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierReleaseAttestation
        )
    )

    verifier = (
        module
        .ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierReleaseAttestationVerifier(
            release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release_attestation=dependency
        )
    )

    assert (
        verifier.release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release_attestation
        is dependency
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release_attestation_verifier_rejects_invalid_dependency() -> None:
    module = importlib.import_module(MODULE)

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierReleaseAttestationVerifier(
            release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release_attestation=object()
        )
