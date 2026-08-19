import importlib

import pytest


def test_confirmation_assessment_release_publication_verifier_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_verifier"
    )

    assert hasattr(
        module,
        "verify_confirmation_assessment_release_publication_identity",
    )


def test_confirmation_assessment_release_publication_verifier_accepts_matching_identity() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_verifier"
    )

    identity = module.verify_confirmation_assessment_release_publication_identity(
        publication_identity=module.compute_confirmation_assessment_release_publication_identity(
            promotion="sha256:" + "1" * 64,
            execution="sha256:" + "2" * 64,
            authority="sha256:" + "3" * 64,
        ),
        promotion="sha256:" + "1" * 64,
        execution="sha256:" + "2" * 64,
        authority="sha256:" + "3" * 64,
    )

    assert identity.startswith("sha256:")


def test_confirmation_assessment_release_publication_verifier_rejects_invalid_identity() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_verifier"
    )

    with pytest.raises(ValueError):
        module.verify_confirmation_assessment_release_publication_identity(
            publication_identity="sha256:" + "9" * 64,
            promotion="sha256:" + "1" * 64,
            execution="sha256:" + "2" * 64,
            authority="sha256:" + "3" * 64,
        )


def test_confirmation_assessment_release_publication_verifier_rejects_invalid_dependency_identity_format() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_verifier"
    )

    with pytest.raises(ValueError):
        module.verify_confirmation_assessment_release_publication_identity(
            publication_identity="sha256:" + "9" * 64,
            promotion="invalid-promotion",
            execution="sha256:" + "2" * 64,
            authority="sha256:" + "3" * 64,
        )
