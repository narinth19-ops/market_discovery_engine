import importlib

import pytest


def test_confirmation_assessment_release_publication_release_package_release_attestation_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestation",
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_preserves_release_package_release_identity() -> None:
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_identity"
    )
    attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation"
    )

    identity = object.__new__(
        identity_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseIdentity
    )

    attestation = (
        attestation_module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestation(
            release_package_release_identity=identity,
        )
    )

    assert attestation.release_package_release_identity is identity


def test_confirmation_assessment_release_publication_release_package_release_attestation_rejects_invalid_release_package_release_identity() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_package_release_attestation"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestation(
            release_package_release_identity="invalid",
        )
