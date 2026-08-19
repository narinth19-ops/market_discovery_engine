import importlib


MODULE = (
    "src.research.reporting."
    "confirmation_assessment_release_publication_authority_wiring"
)


def test_confirmation_assessment_release_publication_authority_wiring_contract_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "build_confirmation_assessment_release_publication_authority",
    )


def test_confirmation_assessment_release_publication_authority_wiring_builds_authority() -> None:
    module = importlib.import_module(MODULE)

    authority_module = importlib.import_module(
        "src.research.reporting."
        "confirmation_assessment_release_publication_authority"
    )

    authority = (
        module.build_confirmation_assessment_release_publication_authority(
            release_chain_identity="sha256:" + "a" * 64,
            assessment_release_chain_identity="sha256:" + "b" * 64,
        )
    )

    assert isinstance(
        authority,
        authority_module.ConfirmationAssessmentReleasePublicationAuthority,
    )

    assert authority.release_chain_identity == (
        "sha256:" + "a" * 64
    )

    assert authority.assessment_release_chain_identity == (
        "sha256:" + "b" * 64
    )


def test_confirmation_assessment_release_publication_authority_wiring_rejects_invalid_identity() -> None:
    module = importlib.import_module(MODULE)

    try:
        module.build_confirmation_assessment_release_publication_authority(
            release_chain_identity=object(),
            assessment_release_chain_identity="sha256:" + "b" * 64,
        )
    except TypeError:
        return

    raise AssertionError(
        "invalid release_chain_identity must be rejected"
    )
