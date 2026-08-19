import importlib

MODULE = (
    "src.research.reporting."
    "confirmation_assessment_release_publication_promotion_wiring"
)


def test_confirmation_assessment_release_publication_promotion_wiring_contract_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "build_confirmation_assessment_release_publication_promotion",
    )


def test_confirmation_assessment_release_publication_promotion_wiring_builds_promotion() -> None:
    module = importlib.import_module(MODULE)

    dependency_module = importlib.import_module(
        "src.research.reporting."
        "confirmation_assessment_release_publication_promotion"
    )

    runner_module = importlib.import_module(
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

    authority = authority_module.ConfirmationAssessmentReleasePublicationAuthority(
        release_chain_identity="release",
        assessment_release_chain_identity="assessment",
    )

    execution = execution_module.ConfirmationAssessmentReleasePublicationExecution(
        authority=authority,
    )

    runner = runner_module.ConfirmationAssessmentReleasePublicationExecutionRunner(
        execution=execution,
    )

    instance = (
        module.build_confirmation_assessment_release_publication_promotion(
            execution=runner,
        )
    )

    assert isinstance(
        instance,
        dependency_module.ConfirmationAssessmentReleasePublicationPromotion,
    )


def test_confirmation_assessment_release_publication_promotion_wiring_rejects_invalid_execution() -> None:
    module = importlib.import_module(MODULE)

    try:
        module.build_confirmation_assessment_release_publication_promotion(
            execution=object(),
        )
    except TypeError:
        return

    raise AssertionError("invalid execution must be rejected")
