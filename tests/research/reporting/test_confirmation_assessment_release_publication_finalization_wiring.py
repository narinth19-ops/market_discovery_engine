import importlib

MODULE = (
    "src.research.reporting."
    "confirmation_assessment_release_publication_finalization_wiring"
)


def test_confirmation_assessment_release_publication_finalization_wiring_contract_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "build_confirmation_assessment_release_publication_finalization",
    )


def test_confirmation_assessment_release_publication_finalization_wiring_builds_finalization() -> None:
    module = importlib.import_module(MODULE)

    dependency_module = importlib.import_module(
        "src.research.reporting."
        "confirmation_assessment_release_publication_finalization"
    )

    promotion_runner_module = importlib.import_module(
        "src.research.reporting."
        "confirmation_assessment_release_publication_promotion_runner"
    )

    promotion_module = importlib.import_module(
        "src.research.reporting."
        "confirmation_assessment_release_publication_promotion"
    )

    execution_runner_module = importlib.import_module(
        "src.research.reporting."
        "confirmation_assessment_release_publication_execution_runner"
    )

    execution_module = importlib.import_module(
        "src.research.reporting."
        "confirmation_assessment_release_publication_execution"
    )

    authority_module = importlib.import_module(
        "src.research.reporting."
        "confirmation_assessment_release_publication_authority"
    )

    authority = (
        authority_module
        .ConfirmationAssessmentReleasePublicationAuthority(
            release_chain_identity="release",
            assessment_release_chain_identity="assessment",
        )
    )

    execution = (
        execution_module
        .ConfirmationAssessmentReleasePublicationExecution(
            authority=authority,
        )
    )

    execution_runner = (
        execution_runner_module
        .ConfirmationAssessmentReleasePublicationExecutionRunner(
            execution=execution,
        )
    )

    promotion = (
        promotion_module
        .ConfirmationAssessmentReleasePublicationPromotion(
            execution=execution_runner,
        )
    )

    promotion_runner = (
        promotion_runner_module
        .ConfirmationAssessmentReleasePublicationPromotionRunner(
            promotion=promotion,
        )
    )

    instance = (
        module
        .build_confirmation_assessment_release_publication_finalization(
            promotion_runner=promotion_runner,
        )
    )

    assert isinstance(
        instance,
        dependency_module.ConfirmationAssessmentReleasePublicationFinalization,
    )


def test_confirmation_assessment_release_publication_finalization_wiring_rejects_invalid_promotion_runner() -> None:
    module = importlib.import_module(MODULE)

    try:
        module.build_confirmation_assessment_release_publication_finalization(
            promotion_runner=object(),
        )
    except TypeError:
        return

    raise AssertionError(
        "invalid promotion_runner must be rejected"
    )
