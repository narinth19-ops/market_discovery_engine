import pytest

import importlib


def test_confirmation_assessment_release_publication_identity_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_identity"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationIdentity",
    )


def test_confirmation_assessment_release_publication_identity_changes_on_publication_mutation() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_identity"
    )

    first = (
        module.ConfirmationAssessmentReleasePublicationIdentity(
            publication_identity="sha256:" + "1" * 64,
        )
    )

    second = (
        module.ConfirmationAssessmentReleasePublicationIdentity(
            publication_identity="sha256:" + "2" * 64,
        )
    )

    assert (
        first.publication_identity
        != second.publication_identity
    )


def test_confirmation_assessment_release_publication_identity_rejects_invalid_identity_format() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_identity"
    )

    with pytest.raises(ValueError):
        module.ConfirmationAssessmentReleasePublicationIdentity(
            publication_identity="invalid",
        )
