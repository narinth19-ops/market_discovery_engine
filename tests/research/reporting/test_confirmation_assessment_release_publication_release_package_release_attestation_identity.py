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


def test_confirmation_assessment_release_publication_release_package_release_attestation_identity_uses_attestation_provenance_chain() -> None:
    attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation"
    )
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_identity"
    )
    release_identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_identity"
    )
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_verifier"
    )

    def make_verifier(digit: str):
        release_identity = (
            release_identity_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseIdentity(
                release_package_release_identity="sha256:" + digit * 64,
            )
        )
        attestation = (
            attestation_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestation(
                release_package_release_identity=release_identity,
            )
        )
        return verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationVerifier(
            release_package_release_attestation=attestation,
        )

    first = identity_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationIdentity(
        release_package_release_attestation_verifier=make_verifier("1"),
    )
    second = identity_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationIdentity(
        release_package_release_attestation_verifier=make_verifier("2"),
    )

    assert (
        first.release_package_release_attestation_identity
        != second.release_package_release_attestation_identity
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_identity_rejects_malformed_nested_release_identity() -> None:
    attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation"
    )
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_identity"
    )
    release_identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_identity"
    )
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_verifier"
    )

    forged_release_identity = release_identity_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseIdentity.__new__(
        release_identity_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseIdentity
    )
    object.__setattr__(
        forged_release_identity,
        "release_package_release_identity",
        "not-a-sha256-identity",
    )
    attestation = attestation_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestation(
        release_package_release_identity=forged_release_identity,
    )
    verifier = verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationVerifier(
        release_package_release_attestation=attestation,
    )

    try:
        identity_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationIdentity(
            release_package_release_attestation_verifier=verifier,
        )
    except ValueError:
        return

    raise AssertionError("malformed nested release identity must be rejected")
