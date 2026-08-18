import importlib

import pytest


def test_confirmation_assessment_release_publication_release_package_attestation_verifier_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_attestation_verifier"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationReleasePackageAttestationVerifier",
    )


def test_confirmation_assessment_release_publication_release_package_attestation_verifier_preserves_release_package_attestation() -> None:
    attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_attestation"
    )
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_attestation_verifier"
    )

    attestation = object.__new__(
        attestation_module.ConfirmationAssessmentReleasePublicationReleasePackageAttestation
    )

    verifier = (
        verifier_module.ConfirmationAssessmentReleasePublicationReleasePackageAttestationVerifier(
            release_package_attestation=attestation,
        )
    )

    assert verifier.release_package_attestation is attestation


def test_confirmation_assessment_release_publication_release_package_attestation_verifier_rejects_invalid_release_package_attestation() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_attestation_verifier"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationReleasePackageAttestationVerifier(
            release_package_attestation="invalid",
        )
