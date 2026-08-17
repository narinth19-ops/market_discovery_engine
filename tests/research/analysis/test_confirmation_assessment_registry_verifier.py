from __future__ import annotations

import importlib


MODULE = (
    "src.research.analysis.confirmation_assessment_registry"
)


def test_confirmation_assessment_registry_verifier_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "verify_confirmation_assessment_registry",
    )


def test_confirmation_assessment_registry_verifier_accepts_valid_registry() -> None:
    module = importlib.import_module(MODULE)

    registry = module.ConfirmationAssessmentRegistry(
        assessment_identities=(
            "sha256:"
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        )
    )

    assert (
        module.verify_confirmation_assessment_registry(registry)
        is registry
    )


def test_confirmation_assessment_registry_verifier_rejects_identity_mutation() -> None:
    module = importlib.import_module(MODULE)

    registry = module.ConfirmationAssessmentRegistry(
        assessment_identities=(
            "sha256:"
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        )
    )

    object.__setattr__(
        registry,
        "registry_identity",
        (
            "sha256:"
            "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
            "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
        ),
    )

    try:
        module.verify_confirmation_assessment_registry(registry)
    except ValueError:
        return

    raise AssertionError(
        "mutated registry identity must be rejected"
    )
