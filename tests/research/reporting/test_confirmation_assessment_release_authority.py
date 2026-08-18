import importlib


def test_confirmation_assessment_release_authority_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_authority"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleaseAuthority",
    )


def test_confirmation_assessment_release_authority_preserves_chain_identity() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_authority"
    )

    authority = module.ConfirmationAssessmentReleaseAuthority(
        release_chain_identity="sha256:" + "1" * 64,
        assessment_release_chain_identity="sha256:" + "2" * 64,
    )

    assert (
        authority.release_chain_identity
        == "sha256:" + "1" * 64
    )

    assert (
        authority.assessment_release_chain_identity
        == "sha256:" + "2" * 64
    )
