import importlib

import pytest


def test_confirmation_assessment_release_publication_execution_runner_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_execution_runner"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationExecutionRunner",
    )


def test_confirmation_assessment_release_publication_execution_runner_preserves_execution() -> None:
    authority_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_authority"
    )
    execution_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_execution"
    )
    runner_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_execution_runner"
    )

    authority = (
        authority_module.ConfirmationAssessmentReleasePublicationAuthority(
            release_chain_identity="sha256:" + "1" * 64,
            assessment_release_chain_identity="sha256:" + "2" * 64,
        )
    )

    execution = (
        execution_module.ConfirmationAssessmentReleasePublicationExecution(
            authority=authority,
        )
    )

    runner = (
        runner_module.ConfirmationAssessmentReleasePublicationExecutionRunner(
            execution=execution,
        )
    )

    assert (
        runner.execution.authority.release_chain_identity
        == "sha256:" + "1" * 64
    )

    assert (
        runner.execution.authority.assessment_release_chain_identity
        == "sha256:" + "2" * 64
    )


def test_confirmation_assessment_release_publication_execution_runner_rejects_invalid_execution() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_execution_runner"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationExecutionRunner(
            execution="invalid",
        )
