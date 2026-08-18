import importlib


def test_confirmation_assessment_release_publication_verifier_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_verifier"
    )

    assert hasattr(
        module,
        "verify_confirmation_assessment_release_publication_identity",
    )


def test_confirmation_assessment_release_publication_verifier_accepts_valid_identity() -> None:
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication"
    )

    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_verifier"
    )

    publication = identity_module.ConfirmationAssessmentReleasePublication(
        promotion="sha256:" + "1" * 64,
        execution="sha256:" + "2" * 64,
        authority="sha256:" + "3" * 64,
    )

    result = (
        verifier_module.verify_confirmation_assessment_release_publication_identity(
            publication_identity=publication.publication_identity,
            promotion=publication.promotion,
            execution=publication.execution,
            authority=publication.authority,
        )
    )

    assert result == publication.publication_identity


def test_confirmation_assessment_release_publication_verifier_rejects_mutation() -> None:
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication"
    )

    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_verifier"
    )

    publication = identity_module.ConfirmationAssessmentReleasePublication(
        promotion="sha256:" + "1" * 64,
        execution="sha256:" + "2" * 64,
        authority="sha256:" + "3" * 64,
    )

    try:
        verifier_module.verify_confirmation_assessment_release_publication_identity(
            publication_identity="sha256:" + "9" * 64,
            promotion=publication.promotion,
            execution=publication.execution,
            authority=publication.authority,
        )
    except ValueError:
        return

    raise AssertionError(
        "mutated publication identity must be rejected"
    )
