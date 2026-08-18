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
    attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation"
    )
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation_verifier"
    )

    attestation = (
        attestation_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestation(
            release_package_release_identity=object()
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
