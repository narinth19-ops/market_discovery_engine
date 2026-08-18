import importlib


def test_confirmation_assessment_release_publication_release_package_release_attestation_identity_verifier_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_identity_verifier"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationIdentityVerifier",
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_identity_verifier_preserves_release_package_release_attestation_identity() -> None:
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_identity"
    )
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_identity_verifier"
    )

    release_attestation_verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_verifier"
    )
    release_attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation"
    )
    release_identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_identity"
    )
    release_package_release_identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_identity"
    )

    identity = release_identity_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationIdentity(
        release_package_release_attestation_verifier=(
            release_attestation_verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationVerifier(
                release_package_release_attestation=(
                    release_attestation_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestation(
                        release_package_release_identity=(
                            release_package_release_identity_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseIdentity.__new__(
                                release_package_release_identity_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseIdentity
                            )
                        )
                    )
                )
            )
        )
    )

    verifier = (
        verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationIdentityVerifier(
            release_package_release_attestation_identity=identity
        )
    )

    assert (
        verifier.release_package_release_attestation_identity
        is identity
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_identity_verifier_rejects_invalid_release_package_release_attestation_identity() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_identity_verifier"
    )

    try:
        module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationIdentityVerifier(
            release_package_release_attestation_identity=object()
        )
    except TypeError:
        return

    raise AssertionError(
        "invalid release_package_release_attestation_identity must be rejected"
    )
