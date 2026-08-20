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
        "release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier"
    )
    module = importlib.import_module(MODULE)

    dependency = (
        attestation_verifier_attestation_module
        .ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestation
        .__new__(
            attestation_verifier_attestation_module
            .ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestation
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


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_rejects_forged_nested_identity() -> None:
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
    release_attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation"
    )
    release_attestation_verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier"
    )
    target_attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation"
    )
    target_module = importlib.import_module(MODULE)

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
    forged_identity_attestation = identity_verifier_attestation_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestation.__new__(
        identity_verifier_attestation_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestation
    )
    object.__setattr__(
        forged_identity_attestation,
        "release_package_release_attestation_release_identity_verifier",
        forged_identity_verifier,
    )
    forged_identity_attestation_verifier = identity_verifier_attestation_verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifier.__new__(
        identity_verifier_attestation_verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifier
    )
    object.__setattr__(
        forged_identity_attestation_verifier,
        "release_package_release_attestation_release_identity_verifier_attestation",
        forged_identity_attestation,
    )
    release = release_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierRelease(
        release_package_release_attestation_release_identity_verifier_attestation_verifier=forged_identity_attestation_verifier,
    )
    release_attestation = release_attestation_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestation(
        release_package_release_attestation_release_identity_verifier_attestation_verifier_release=release,
    )
    forged_release_attestation_verifier = release_attestation_verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifier.__new__(
        release_attestation_verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifier
    )
    object.__setattr__(
        forged_release_attestation_verifier,
        "release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation",
        release_attestation,
    )
    target_attestation = target_attestation_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestation(
        release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier=forged_release_attestation_verifier,
    )

    try:
        target_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifier(
            release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation=target_attestation,
        )
    except ValueError:
        return

    raise AssertionError("forged nested identity must be rejected")
