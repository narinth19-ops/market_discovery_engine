import importlib


def test_confirmation_assessment_release_execution_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_execution"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleaseExecution",
    )


def test_confirmation_assessment_release_execution_preserves_authority() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_execution"
    )

    authority_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_authority"
    )

    authority = authority_module.ConfirmationAssessmentReleaseAuthority(
        release_chain_identity="sha256:" + "1" * 64,
        assessment_release_chain_identity="sha256:" + "2" * 64,
    )

    execution = module.ConfirmationAssessmentReleaseExecution(
        authority=authority,
    )

    assert (
        execution.authority.release_chain_identity
        == "sha256:" + "1" * 64
    )

    assert (
        execution.authority.assessment_release_chain_identity
        == "sha256:" + "2" * 64
    )
