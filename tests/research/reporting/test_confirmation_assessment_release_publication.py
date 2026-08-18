import importlib


def test_confirmation_assessment_release_publication_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublication",
    )


def test_confirmation_assessment_release_publication_preserves_source_identity() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication"
    )

    first = module.ConfirmationAssessmentReleasePublication(
        promotion="sha256:" + "1" * 64,
        execution="sha256:" + "2" * 64,
        authority="sha256:" + "3" * 64,
        publication_identity="sha256:" + "4" * 64,
    )

    changed = module.ConfirmationAssessmentReleasePublication(
        promotion="sha256:" + "9" * 64,
        execution="sha256:" + "2" * 64,
        authority="sha256:" + "3" * 64,
        publication_identity="sha256:" + "4" * 64,
    )

    assert first.publication_identity != changed.publication_identity


def test_confirmation_assessment_release_publication_binds_inputs() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication"
    )

    publication = module.ConfirmationAssessmentReleasePublication(
        promotion="sha256:" + "1" * 64,
        execution="sha256:" + "2" * 64,
        authority="sha256:" + "3" * 64,
        publication_identity="sha256:" + "4" * 64,
    )

    assert publication.promotion == "sha256:" + "1" * 64
    assert publication.execution == "sha256:" + "2" * 64
    assert publication.authority == "sha256:" + "3" * 64
    assert publication.publication_identity == "sha256:" + "4" * 64
