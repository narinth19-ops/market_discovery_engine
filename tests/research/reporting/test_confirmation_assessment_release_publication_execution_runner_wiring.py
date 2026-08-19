import importlib


MODULE = (
    "src.research.reporting."
    "confirmation_assessment_release_publication_execution_runner_wiring"
)


def test_confirmation_assessment_release_publication_execution_runner_wiring_contract_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "build_confirmation_assessment_release_publication_execution_runner",
    )


def test_confirmation_assessment_release_publication_execution_runner_wiring_builds_runner() -> None:
    module = importlib.import_module(MODULE)

    execution_module = importlib.import_module(
        "src.research.reporting."
        "confirmation_assessment_release_publication_execution"
    )

    runner_module = importlib.import_module(
        "src.research.reporting."
        "confirmation_assessment_release_publication_execution_runner"
    )

    authority_module = importlib.import_module(
        "src.research.reporting."
        "confirmation_assessment_release_publication_authority"
    )

    authority = (
        authority_module
        .ConfirmationAssessmentReleasePublicationAuthority(
            release_chain_identity="sha256:" + "a" * 64,
            assessment_release_chain_identity="sha256:" + "b" * 64,
        )
    )

    execution = (
        execution_module
        .ConfirmationAssessmentReleasePublicationExecution(
            authority=authority,
        )
    )

    runner = (
        module
        .build_confirmation_assessment_release_publication_execution_runner(
            execution=execution,
        )
    )

    assert isinstance(
        runner,
        runner_module
        .ConfirmationAssessmentReleasePublicationExecutionRunner,
    )

    assert runner.execution is execution


def test_confirmation_assessment_release_publication_execution_runner_wiring_rejects_invalid_execution() -> None:
    module = importlib.import_module(MODULE)

    try:
        module.build_confirmation_assessment_release_publication_execution_runner(
            execution=object(),
        )
    except TypeError:
        return

    raise AssertionError(
        "invalid execution must be rejected"
    )
