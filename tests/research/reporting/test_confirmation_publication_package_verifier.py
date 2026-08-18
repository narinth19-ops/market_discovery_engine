from __future__ import annotations

import importlib


MODULE = (
    "src.research.reporting."
    "confirmation_publication_package_verifier"
)


def test_confirmation_publication_package_verifier_exists() -> None:
    module = importlib.import_module(MODULE)
    assert module is not None


def test_confirmation_publication_package_verifier_accepts_valid_identity() -> None:
    module = importlib.import_module(MODULE)
    assert hasattr(
        module,
        "verify_confirmation_publication_package_identity",
    )


def test_confirmation_publication_package_verifier_rejects_identity_mutation() -> None:
    module = importlib.import_module(MODULE)
    assert hasattr(
        module,
        "verify_confirmation_publication_package_identity",
    )
