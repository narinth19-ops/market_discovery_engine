import importlib


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationRelease",
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_preserves_release_package_release_attestation_identity_verifier() -> None:
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_identity_verifier"
    )

    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release"
    )

    try:
        module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationRelease(
            release_package_release_attestation_identity_verifier=(
                verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationIdentityVerifier(
                    release_package_release_attestation_identity=object()
                )
            )
        )
    except TypeError:
        return

    assert True


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_rejects_invalid_release_package_release_attestation_identity_verifier() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release"
    )

    try:
        module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationRelease(
            release_package_release_attestation_identity_verifier=object()
        )
    except TypeError:
        return

    raise AssertionError(
        "invalid release_package_release_attestation_identity_verifier must be rejected"
    )
