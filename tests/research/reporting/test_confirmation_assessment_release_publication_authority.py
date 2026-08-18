import importlib


def test_confirmation_assessment_release_publication_authority_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_authority"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationAuthority",
    )


def test_confirmation_assessment_release_publication_authority_preserves_chain_identity() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_authority"
    )

    authority = module.ConfirmationAssessmentReleasePublicationAuthority(
        release_chain_identity="sha256:" + "1" * 64,
        assessment_release_publication_chain_identity="sha256:" + "2" * 64,
    )

    assert (
        authority.release_chain_identity
        == "sha256:" + "1" * 64
    )

    assert (
        authority.assessment_release_publication_chain_identity
        == "sha256:" + "2" * 64
    )
