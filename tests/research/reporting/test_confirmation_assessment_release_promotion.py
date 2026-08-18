import importlib


def test_confirmation_assessment_release_promotion_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_promotion"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePromotion",
    )


def test_confirmation_assessment_release_promotion_requires_execution() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_promotion"
    )

    assert module.ConfirmationAssessmentReleasePromotion is not None


def test_confirmation_assessment_release_promotion_accepts_execution() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_promotion"
    )

    execution_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_execution"
    )

    authority_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_authority"
    )

    authority = authority_module.ConfirmationAssessmentReleaseAuthority(
        release_chain_identity="sha256:" + "1" * 64,
        assessment_release_chain_identity="sha256:" + "2" * 64,
    )

    execution = execution_module.ConfirmationAssessmentReleaseExecution(
        authority=authority,
    )

    promotion = module.ConfirmationAssessmentReleasePromotion(
        execution=execution,
    )

    assert (
        promotion.execution.authority.release_chain_identity
        == "sha256:" + "1" * 64
    )
