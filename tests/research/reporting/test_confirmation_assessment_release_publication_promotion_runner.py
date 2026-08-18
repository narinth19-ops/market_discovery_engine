import importlib

import pytest


def test_confirmation_assessment_release_publication_promotion_runner_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_promotion_runner"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationPromotionRunner",
    )


def test_confirmation_assessment_release_publication_promotion_runner_preserves_promotion() -> None:
    authority_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_authority"
    )
    execution_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_execution"
    )
    execution_runner_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_execution_runner"
    )
    promotion_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_promotion"
    )
    runner_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_promotion_runner"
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

    execution_runner = (
        execution_runner_module.ConfirmationAssessmentReleasePublicationExecutionRunner(
            execution=execution,
        )
    )

    promotion = (
        promotion_module.ConfirmationAssessmentReleasePublicationPromotion(
            execution=execution_runner,
        )
    )

    runner = (
        runner_module.ConfirmationAssessmentReleasePublicationPromotionRunner(
            promotion=promotion,
        )
    )

    assert (
        runner.promotion.execution.execution.authority.release_chain_identity
        == "sha256:" + "1" * 64
    )

    assert (
        runner.promotion.execution.execution.authority.assessment_release_chain_identity
        == "sha256:" + "2" * 64
    )


def test_confirmation_assessment_release_publication_promotion_runner_rejects_invalid_promotion() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_promotion_runner"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationPromotionRunner(
            promotion="invalid",
        )
