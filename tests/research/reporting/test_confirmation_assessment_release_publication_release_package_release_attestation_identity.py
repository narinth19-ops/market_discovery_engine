import importlib


def test_confirmation_assessment_release_publication_release_package_release_attestation_identity_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_identity"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationIdentity",
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_identity_preserves_release_package_release_attestation_verifier() -> None:
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_verifier"
    )
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_identity"
    )

    verifier = verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationVerifier.__new__(
        verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationVerifier
    )

    identity = (
        identity_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationIdentity(
            release_package_release_attestation_verifier=verifier
        )
    )

    assert (
        identity.release_package_release_attestation_verifier
        is verifier
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_identity_rejects_invalid_release_package_release_attestation_verifier() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_identity"
    )

    try:
        module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationIdentity(
            release_package_release_attestation_verifier=object()
        )
    except TypeError:
        return

    raise AssertionError(
        "invalid release_package_release_attestation_verifier must be rejected"
    )
