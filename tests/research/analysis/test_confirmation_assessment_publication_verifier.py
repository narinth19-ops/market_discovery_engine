import importlib


MODULE = (
    "src.research.analysis.confirmation_assessment_publication_verifier"
)


def test_confirmation_assessment_publication_verifier_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "verify_confirmation_assessment_publication",
    )


def test_confirmation_assessment_publication_verifier_accepts_valid_publication() -> None:
    module = importlib.import_module(MODULE)

    assessment_attestation_identity = (
        "sha256:"
        "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
        "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
    )
    assessment_registry_identity = (
        "sha256:"
        "cccccccccccccccccccccccccccccccc"
        "cccccccccccccccccccccccccccccccc"
    )

    publication = module.ConfirmationAssessmentPublication(
        publication_identity=(
            module.compute_confirmation_assessment_publication_identity(
                assessment_attestation_identity=(
                    assessment_attestation_identity
                ),
                assessment_registry_identity=(
                    assessment_registry_identity
                ),
            )
        ),
        assessment_attestation_identity=(
            assessment_attestation_identity
        ),
        assessment_registry_identity=(
            assessment_registry_identity
        ),
    )

    assert (
        module.verify_confirmation_assessment_publication(
            publication
        )
        is publication
    )


def test_confirmation_assessment_publication_verifier_rejects_identity_mutation() -> None:
    module = importlib.import_module(MODULE)

    publication = module.ConfirmationAssessmentPublication(
        publication_identity=(
            "sha256:"
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
        ),
        assessment_attestation_identity=(
            "sha256:"
            "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
            "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
        ),
        assessment_registry_identity=(
            "sha256:"
            "cccccccccccccccccccccccccccccccc"
            "cccccccccccccccccccccccccccccccc"
        ),
    )

    object.__setattr__(
        publication,
        "publication_identity",
        (
            "sha256:"
            "dddddddddddddddddddddddddddddddd"
            "dddddddddddddddddddddddddddddddd"
        ),
    )

    try:
        module.verify_confirmation_assessment_publication(
            publication
        )
    except ValueError:
        return

    raise AssertionError(
        "mutated publication identity must be rejected"
    )
