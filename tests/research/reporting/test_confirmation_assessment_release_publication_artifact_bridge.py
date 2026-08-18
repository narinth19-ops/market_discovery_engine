import importlib

import pytest


def test_confirmation_assessment_release_publication_artifact_bridge_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_bridge"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationArtifactBridge",
    )


def test_confirmation_assessment_release_publication_artifact_bridge_preserves_finalization() -> None:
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
    promotion_runner_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_promotion_runner"
    )
    finalization_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_finalization"
    )
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_finalization_verifier"
    )
    bridge_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_bridge"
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

    promotion_runner = (
        promotion_runner_module.ConfirmationAssessmentReleasePublicationPromotionRunner(
            promotion=promotion,
        )
    )

    finalization = (
        finalization_module.ConfirmationAssessmentReleasePublicationFinalization(
            promotion=promotion_runner,
        )
    )

    verifier = (
        verifier_module.ConfirmationAssessmentReleasePublicationFinalizationVerifier(
            finalization=finalization,
        )
    )

    bridge = (
        bridge_module.ConfirmationAssessmentReleasePublicationArtifactBridge(
            finalization=verifier,
        )
    )

    assert (
        bridge.finalization.finalization.promotion.promotion.execution.execution.authority.release_chain_identity
        == "sha256:" + "1" * 64
    )

    assert (
        bridge.finalization.finalization.promotion.promotion.execution.execution.authority.assessment_release_chain_identity
        == "sha256:" + "2" * 64
    )


def test_confirmation_assessment_release_publication_artifact_bridge_rejects_invalid_finalization() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_bridge"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationArtifactBridge(
            finalization="invalid",
        )
