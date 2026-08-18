import importlib
import pytest


def test_confirmation_assessment_release_publication_execution_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_execution"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationExecution",
    )


def test_confirmation_assessment_release_publication_execution_preserves_authority() -> None:
    authority_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_authority"
    )

    execution_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_execution"
    )

    authority = (
        authority_module.ConfirmationAssessmentReleasePublicationAuthority(
            release_chain_identity="sha256:" + "1" * 64,
            assessment_release_publication_chain_identity=(
                "sha256:" + "2" * 64
            ),
        )
    )

    execution = (
        execution_module.ConfirmationAssessmentReleasePublicationExecution(
            authority=authority,
        )
    )

    assert (
        execution.authority.release_chain_identity
        == "sha256:" + "1" * 64
    )

    assert (
        execution.authority.assessment_release_publication_chain_identity
        == "sha256:" + "2" * 64
    )


def test_confirmation_assessment_release_publication_execution_requires_authority() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_execution"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationExecution(
            authority="invalid",
        )
