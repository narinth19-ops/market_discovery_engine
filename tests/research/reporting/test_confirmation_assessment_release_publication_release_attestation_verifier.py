import importlib

import pytest


def test_confirmation_assessment_release_publication_release_attestation_verifier_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_attestation_verifier"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationReleaseAttestationVerifier",
    )


def test_confirmation_assessment_release_publication_release_attestation_verifier_preserves_release_attestation() -> None:
    release_identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_identity"
    )
    attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_attestation"
    )
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_attestation_verifier"
    )

    release_identity = object.__new__(
        release_identity_module.ConfirmationAssessmentReleasePublicationReleaseIdentity
    )

    release_attestation = object.__new__(
        attestation_module.ConfirmationAssessmentReleasePublicationReleaseAttestation
    )

    object.__setattr__(
        release_attestation,
        "release_identity",
        release_identity,
    )

    verifier = (
        verifier_module.ConfirmationAssessmentReleasePublicationReleaseAttestationVerifier(
            release_attestation=release_attestation,
        )
    )

    assert verifier.release_attestation is release_attestation


def test_confirmation_assessment_release_publication_release_attestation_verifier_rejects_invalid_release_attestation() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_attestation_verifier"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationReleaseAttestationVerifier(
            release_attestation="invalid",
        )
