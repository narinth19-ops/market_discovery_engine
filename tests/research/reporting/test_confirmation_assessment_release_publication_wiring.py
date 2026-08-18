import importlib


def test_confirmation_assessment_release_publication_wiring_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_wiring"
    )

    assert hasattr(
        module,
        "build_confirmation_assessment_release_publication",
    )


def test_confirmation_assessment_release_publication_wiring_preserves_source_identity() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_wiring"
    )

    first = module.build_confirmation_assessment_release_publication(
        promotion="sha256:" + "1" * 64,
        execution="sha256:" + "2" * 64,
        authority="sha256:" + "3" * 64,
        publication_identity="sha256:" + "4" * 64,
    )

    changed = module.build_confirmation_assessment_release_publication(
        promotion="sha256:" + "9" * 64,
        execution="sha256:" + "2" * 64,
        authority="sha256:" + "3" * 64,
        publication_identity="sha256:" + "4" * 64,
    )

    assert first.publication_identity != changed.publication_identity


def test_confirmation_assessment_release_publication_wiring_binds_inputs() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_wiring"
    )

    publication = module.build_confirmation_assessment_release_publication(
        promotion="sha256:" + "1" * 64,
        execution="sha256:" + "2" * 64,
        authority="sha256:" + "3" * 64,
        publication_identity="sha256:" + "4" * 64,
    )

    assert publication.promotion == "sha256:" + "1" * 64
    assert publication.execution == "sha256:" + "2" * 64
    assert publication.authority == "sha256:" + "3" * 64
    assert publication.publication_identity == "sha256:" + "4" * 64
