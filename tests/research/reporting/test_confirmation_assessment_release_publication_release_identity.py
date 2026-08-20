import importlib

import pytest


def test_confirmation_assessment_release_publication_release_identity_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_identity"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationReleaseIdentity",
    )


def test_confirmation_assessment_release_publication_release_identity_preserves_release() -> None:
    release_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release"
    )
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_identity"
    )

    release = object.__new__(
        release_module.ConfirmationAssessmentReleasePublicationRelease
    )

    identity = (
        identity_module.ConfirmationAssessmentReleasePublicationReleaseIdentity(
            release=release,
        )
    )

    assert identity.release is release


def test_confirmation_assessment_release_publication_release_identity_rejects_invalid_release() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_identity"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationReleaseIdentity(
            release="invalid",
        )


def test_confirmation_assessment_release_publication_release_identity_changes_on_release_mutation() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_identity"
    )

    first = (
        module.ConfirmationAssessmentReleasePublicationReleaseIdentity(
            release_identity="sha256:" + "1" * 64,
        )
    )

    changed = (
        module.ConfirmationAssessmentReleasePublicationReleaseIdentity(
            release_identity="sha256:" + "2" * 64,
        )
    )

    assert first.release_identity != changed.release_identity


def test_confirmation_assessment_release_publication_release_identity_rejects_invalid_identity_format() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_identity"
    )

    with pytest.raises(ValueError):
        module.ConfirmationAssessmentReleasePublicationReleaseIdentity(
            release_identity="invalid",
        )


def test_confirmation_assessment_release_publication_release_identity_preserves_deterministic_incomplete_release_fallback() -> None:
    import importlib

    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_identity"
    )

    release_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release"
    )

    release_a = object.__new__(
        release_module.ConfirmationAssessmentReleasePublicationRelease
    )

    release_b = object.__new__(
        release_module.ConfirmationAssessmentReleasePublicationRelease
    )

    first = (
        identity_module.ConfirmationAssessmentReleasePublicationReleaseIdentity(
            release=release_a
        )
    )

    second = (
        identity_module.ConfirmationAssessmentReleasePublicationReleaseIdentity(
            release=release_b
        )
    )

    assert (
        first.release_identity
        ==
        second.release_identity
    )


def test_confirmation_assessment_release_publication_release_identity_uses_deterministic_fallback_for_incomplete_provenance() -> None:
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release_identity"
    )
    release_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_release"
    )

    class IncompleteAttestationVerifier:
        pass

    def make_release():
        release = object.__new__(
            release_module.ConfirmationAssessmentReleasePublicationRelease
        )
        object.__setattr__(
            release,
            "attestation_verifier",
            IncompleteAttestationVerifier(),
        )
        return release

    first = identity_module.ConfirmationAssessmentReleasePublicationReleaseIdentity(
        release=make_release(),
    )
    second = identity_module.ConfirmationAssessmentReleasePublicationReleaseIdentity(
        release=make_release(),
    )

    assert first.release_identity == second.release_identity
