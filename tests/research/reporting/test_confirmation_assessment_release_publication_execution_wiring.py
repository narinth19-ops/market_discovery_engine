import importlib


MODULE = (
    "src.research.reporting."
    "confirmation_assessment_release_publication_execution_wiring"
)


def test_confirmation_assessment_release_publication_execution_wiring_contract_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "build_confirmation_assessment_release_publication_execution",
    )


def test_confirmation_assessment_release_publication_execution_wiring_builds_execution() -> None:
    module = importlib.import_module(MODULE)

    authority_module = importlib.import_module(
        "src.research.reporting."
        "confirmation_assessment_release_publication_authority"
    )

    execution_module = importlib.import_module(
        "src.research.reporting."
        "confirmation_assessment_release_publication_execution"
    )

    authority = (
        authority_module
        .ConfirmationAssessmentReleasePublicationAuthority(
            release_chain_identity="sha256:" + "a" * 64,
            assessment_release_chain_identity="sha256:" + "b" * 64,
        )
    )

    execution = (
        module.build_confirmation_assessment_release_publication_execution(
            authority=authority,
        )
    )

    assert isinstance(
        execution,
        execution_module.ConfirmationAssessmentReleasePublicationExecution,
    )

    assert execution.authority is authority


def test_confirmation_assessment_release_publication_execution_wiring_rejects_invalid_authority() -> None:
    module = importlib.import_module(MODULE)

    try:
        module.build_confirmation_assessment_release_publication_execution(
            authority=object(),
        )
    except TypeError:
        return

    raise AssertionError(
        "invalid authority must be rejected"
    )
