import importlib

import pytest


def test_confirmation_assessment_release_publication_release_package_attestation_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_attestation"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationReleasePackageAttestation",
    )


def test_confirmation_assessment_release_publication_release_package_attestation_preserves_release_package_identity() -> None:
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_identity"
    )
    attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_attestation"
    )

    identity = object.__new__(
        identity_module.ConfirmationAssessmentReleasePublicationReleasePackageIdentity
    )

    attestation = (
        attestation_module.ConfirmationAssessmentReleasePublicationReleasePackageAttestation(
            release_package_identity=identity,
        )
    )

    assert attestation.release_package_identity is identity


def test_confirmation_assessment_release_publication_release_package_attestation_rejects_invalid_release_package_identity() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_attestation"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationReleasePackageAttestation(
            release_package_identity="invalid",
        )
