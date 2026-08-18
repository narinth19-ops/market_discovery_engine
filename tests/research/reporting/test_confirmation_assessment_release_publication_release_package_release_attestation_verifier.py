from __future__ import annotations

import importlib

import pytest


def test_confirmation_assessment_release_publication_release_package_release_attestation_verifier_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_verifier"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationVerifier",
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_verifier_preserves_release_package_release_attestation() -> None:
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_identity"
    )
    attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation"
    )
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_verifier"
    )
    release_verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_verifier"
    )
    release_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release"
    )
    attestation_verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_attestation_verifier"
    )
    package_attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_attestation"
    )
    package_identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_identity"
    )
    package_verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_verifier"
    )
    package_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package"
    )
    package_identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_identity"
    )
    package_release_attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_attestation"
    )
    release_attestation_verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_attestation_verifier"
    )

    attestation = (
        attestation_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestation(
            release_package_release_identity=(
            identity_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseIdentity(
                release_package_release_verifier=(
                    release_verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseVerifier(
                        release_package_release=(
                            release_module.ConfirmationAssessmentReleasePublicationReleasePackageRelease(
                                release_package_attestation_verifier=(
                                    attestation_verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageAttestationVerifier(
                                        release_package_attestation=(
                                            package_attestation_module.ConfirmationAssessmentReleasePublicationReleasePackageAttestation(
                                                release_package_identity=(
                                                    package_identity_module.ConfirmationAssessmentReleasePublicationReleasePackageIdentity(
                                                        release_package_verifier=(
                                                            package_verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageVerifier(
                                                                release_package=(
                                                                    package_module.ConfirmationAssessmentReleasePublicationReleasePackage(
                                                                        release_attestation_verifier=(
                                                                            release_attestation_verifier_module.ConfirmationAssessmentReleasePublicationReleaseAttestationVerifier.__new__(
                                                                                release_attestation_verifier_module.ConfirmationAssessmentReleasePublicationReleaseAttestationVerifier
                                                                            )
                                                                        )
                                                                    )
                                                                )
                                                            )
                                                        )
                                                    )
                                                )
                                            )
                                        )
                                    )
                                )
                            )
                        )
                    )
                )
            )
        )
        )
    )

    verifier = (
        verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationVerifier(
            release_package_release_attestation=attestation
        )
    )

    assert (
        verifier.release_package_release_attestation
        is attestation
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_verifier_rejects_invalid_release_package_release_attestation() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_verifier"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationVerifier(
            release_package_release_attestation=object()
        )
