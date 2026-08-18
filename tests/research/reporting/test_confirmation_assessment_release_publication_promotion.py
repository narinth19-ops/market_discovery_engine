import importlib

import pytest


def test_confirmation_assessment_release_publication_promotion_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_promotion"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationPromotion",
    )


def test_confirmation_assessment_release_publication_promotion_preserves_execution() -> None:
    authority_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_authority"
    )
    execution_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_execution"
    )
    runner_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_execution_runner"
    )
    promotion_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_promotion"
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

    promotion = (
        promotion_module.ConfirmationAssessmentReleasePublicationPromotion(
            execution=runner,
        )
    )

    assert (
        promotion.execution.execution.authority.release_chain_identity
        == "sha256:" + "1" * 64
    )

    assert (
        promotion.execution.execution.authority.assessment_release_chain_identity
        == "sha256:" + "2" * 64
    )


def test_confirmation_assessment_release_publication_promotion_rejects_invalid_execution() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_promotion"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationPromotion(
            execution="invalid",
        )
