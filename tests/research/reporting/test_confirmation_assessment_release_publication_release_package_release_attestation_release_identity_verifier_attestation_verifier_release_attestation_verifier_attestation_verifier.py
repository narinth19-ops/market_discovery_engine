import importlib


MODULE = (
    "src.research.reporting."
    "confirmation_assessment_release_publication_release_package_release_attestation_"
    "release_identity_verifier_attestation_verifier_release_attestation_verifier_"
    "attestation_verifier"
)


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_contract_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifier",
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_preserves_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation() -> None:
    attestation_verifier_attestation_module = importlib.import_module(
        "src.research.reporting."
        "confirmation_assessment_release_publication_release_package_release_attestation_"
        "release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation"
    )
    module = importlib.import_module(MODULE)

    dependency = (
        attestation_verifier_attestation_module
        .ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifier
        .__new__(
            attestation_verifier_attestation_module
            .ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifier
        )
    )

    instance = (
        module
        .ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifier(
            release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation=dependency
        )
    )

    assert (
        instance.release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation
        is dependency
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_rejects_invalid_dependency() -> None:
    module = importlib.import_module(MODULE)

    try:
        module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifier(
            release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation=object()
        )
    except TypeError:
        return

    raise AssertionError("invalid dependency must be rejected")
