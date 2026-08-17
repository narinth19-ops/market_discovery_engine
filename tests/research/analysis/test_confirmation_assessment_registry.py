from __future__ import annotations

import importlib


MODULE = (
    "src.research.analysis.confirmation_assessment_registry"
)


def test_confirmation_assessment_registry_module_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "ConfirmationAssessmentRegistry",
    )


def test_confirmation_assessment_registry_identity_is_deterministic() -> None:
    module = importlib.import_module(MODULE)

    first = module.compute_confirmation_assessment_registry_identity(
        (
            "sha256:"
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        )
    )

    second = module.compute_confirmation_assessment_registry_identity(
        (
            "sha256:"
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        )
    )

    assert first == second


def test_confirmation_assessment_registry_identity_changes_when_assessment_changes() -> None:
    module = importlib.import_module(MODULE)

    first = module.compute_confirmation_assessment_registry_identity(
        (
            "sha256:"
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        )
    )

    changed = module.compute_confirmation_assessment_registry_identity(
        (
            "sha256:"
            "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
            "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
        )
    )

    assert first != changed
