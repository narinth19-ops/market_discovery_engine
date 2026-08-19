import importlib
import pytest


def test_confirmation_assessment_release_publication_artifact_identity_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_identity"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationArtifactIdentity",
    )


def test_confirmation_assessment_release_publication_artifact_identity_preserves_bridge_identity() -> None:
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
    finalization_verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_finalization_verifier"
    )
    bridge_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_bridge"
    )
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_identity"
    )

    authority = authority_module.ConfirmationAssessmentReleasePublicationAuthority(
        release_chain_identity="sha256:" + "1" * 64,
        assessment_release_chain_identity="sha256:" + "2" * 64,
    )

    execution = execution_module.ConfirmationAssessmentReleasePublicationExecution(
        authority=authority,
    )

    execution_runner = execution_runner_module.ConfirmationAssessmentReleasePublicationExecutionRunner(
        execution=execution,
    )

    promotion = promotion_module.ConfirmationAssessmentReleasePublicationPromotion(
        execution=execution_runner,
    )

    promotion_runner = promotion_runner_module.ConfirmationAssessmentReleasePublicationPromotionRunner(
        promotion=promotion,
    )

    finalization = finalization_module.ConfirmationAssessmentReleasePublicationFinalization(
        promotion=promotion_runner,
    )

    verifier = finalization_verifier_module.ConfirmationAssessmentReleasePublicationFinalizationVerifier(
        finalization=finalization,
    )

    bridge = bridge_module.ConfirmationAssessmentReleasePublicationArtifactBridge(
        finalization=verifier,
    )

    artifact_identity = identity_module.ConfirmationAssessmentReleasePublicationArtifactIdentity(
        artifact_bridge=bridge,
    )

    assert (
        artifact_identity.artifact_bridge.finalization.finalization.promotion.promotion.execution.execution.authority.release_chain_identity
        == "sha256:" + "1" * 64
    )

    assert (
        artifact_identity.artifact_bridge.finalization.finalization.promotion.promotion.execution.execution.authority.assessment_release_chain_identity
        == "sha256:" + "2" * 64
    )


def test_confirmation_assessment_release_publication_artifact_identity_changes_on_bridge_mutation() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_identity"
    )

    first = module.ConfirmationAssessmentReleasePublicationArtifactIdentity(
        artifact_bridge_identity="sha256:" + "1" * 64,
    )

    changed = module.ConfirmationAssessmentReleasePublicationArtifactIdentity(
        artifact_bridge_identity="sha256:" + "9" * 64,
    )

    assert first.artifact_identity != changed.artifact_identity


def test_confirmation_assessment_release_publication_artifact_identity_rejects_invalid_bridge() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_identity"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationArtifactIdentity(
            artifact_bridge="invalid",
        )


def test_confirmation_assessment_release_publication_artifact_identity_rejects_invalid_bridge_identity_format() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_identity"
    )

    with pytest.raises(ValueError):
        module.ConfirmationAssessmentReleasePublicationArtifactIdentity(
            artifact_bridge_identity="invalid-bridge",
        )
