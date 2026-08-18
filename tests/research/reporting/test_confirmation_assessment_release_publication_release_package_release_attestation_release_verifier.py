import importlib


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_verifier_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_verifier"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseVerifier",
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_verifier_preserves_release_package_release_attestation_release() -> None:
    release_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release"
    )
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_verifier"
    )

    release = release_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationRelease(
        release_package_release_attestation_identity_verifier=object()
    )

    verifier = verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseVerifier(
        release_package_release_attestation_release=release
    )

    assert (
        verifier.release_package_release_attestation_release
        is release
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_verifier_rejects_invalid_release_package_release_attestation_release() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_verifier"
    )

    try:
        module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseVerifier(
            release_package_release_attestation_release=object()
        )
    except TypeError:
        return

    raise AssertionError(
        "invalid release_package_release_attestation_release must be rejected"
    )
