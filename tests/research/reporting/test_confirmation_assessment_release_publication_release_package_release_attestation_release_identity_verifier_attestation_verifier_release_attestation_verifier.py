import importlib


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifier",
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_preserves_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation() -> None:
    attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation"
    )
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier"
    )

    release_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release"
    )

    attestation = (
        attestation_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestation(
            release_package_release_attestation_release_identity_verifier_attestation_verifier_release=(
                release_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierRelease.__new__(
                    release_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierRelease
                )
            )
        )
    )

    verifier = (
        module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifier(
            release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation=attestation
        )
    )

    assert (
        verifier.release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation
        is attestation
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_rejects_invalid_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier"
    )

    try:
        module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifier(
            release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation=object()
        )
    except TypeError:
        return

    raise AssertionError(
        "invalid release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation must be rejected"
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_rejects_forged_nested_identity() -> None:
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity"
    )
    identity_verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier"
    )
    identity_verifier_attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation"
    )
    identity_verifier_attestation_verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier"
    )
    release_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release"
    )
    attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation"
    )
    target_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier"
    )

    forged_identity = identity_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentity.__new__(
        identity_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentity
    )
    object.__setattr__(
        forged_identity,
        "release_package_release_attestation_release_identity",
        "not-a-sha256-identity",
    )
    forged_identity_verifier = identity_verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifier.__new__(
        identity_verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifier
    )
    object.__setattr__(
        forged_identity_verifier,
        "release_package_release_attestation_release_identity",
        forged_identity,
    )
    forged_identity_verifier_attestation = identity_verifier_attestation_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestation.__new__(
        identity_verifier_attestation_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestation
    )
    object.__setattr__(
        forged_identity_verifier_attestation,
        "release_package_release_attestation_release_identity_verifier",
        forged_identity_verifier,
    )
    forged_identity_verifier_attestation_verifier = identity_verifier_attestation_verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifier.__new__(
        identity_verifier_attestation_verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifier
    )
    object.__setattr__(
        forged_identity_verifier_attestation_verifier,
        "release_package_release_attestation_release_identity_verifier_attestation",
        forged_identity_verifier_attestation,
    )
    release = release_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierRelease(
        release_package_release_attestation_release_identity_verifier_attestation_verifier=forged_identity_verifier_attestation_verifier,
    )
    attestation = attestation_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestation(
        release_package_release_attestation_release_identity_verifier_attestation_verifier_release=release,
    )

    try:
        target_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifier(
            release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation=attestation,
        )
    except ValueError:
        return

    raise AssertionError("forged nested identity must be rejected")
