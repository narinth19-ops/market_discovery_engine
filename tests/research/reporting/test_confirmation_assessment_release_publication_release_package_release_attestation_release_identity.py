from __future__ import annotations

import importlib


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentity",
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_preserves_release_package_release_attestation_release_verifier() -> None:
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_verifier"
    )
    release_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release"
    )
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity"
    )

    identity = module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentity(
        release_package_release_attestation_release_verifier=(
            verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseVerifier(
                release_package_release_attestation_release=(
                    release_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationRelease.__new__(
                        release_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationRelease
                    )
                )
            )
        )
    )

    assert (
        identity.release_package_release_attestation_release_verifier
        is not None
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_rejects_invalid_release_package_release_attestation_release_verifier() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity"
    )

    try:
        module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentity(
            release_package_release_attestation_release_verifier=object()
        )
    except TypeError:
        return

    raise AssertionError(
        "invalid release_package_release_attestation_release_verifier must be rejected"
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_uses_release_provenance_chain() -> None:
    attestation_identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_identity"
    )
    attestation_identity_verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_identity_verifier"
    )
    release_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release"
    )
    release_verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_verifier"
    )
    target_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_release_identity"
    )

    def make_verifier(digit: str):
        attestation_identity = (
            attestation_identity_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationIdentity(
                release_package_release_attestation_identity=(
                    "sha256:" + digit * 64
                ),
            )
        )
        identity_verifier = (
            attestation_identity_verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationIdentityVerifier(
                release_package_release_attestation_identity=attestation_identity,
            )
        )
        release = release_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationRelease(
            release_package_release_attestation_identity_verifier=identity_verifier,
        )
        return release_verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseVerifier(
            release_package_release_attestation_release=release,
        )

    first = target_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentity(
        release_package_release_attestation_release_verifier=make_verifier("1"),
    )
    second = target_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentity(
        release_package_release_attestation_release_verifier=make_verifier("2"),
    )

    assert (
        first.release_package_release_attestation_release_identity
        != second.release_package_release_attestation_release_identity
    )
