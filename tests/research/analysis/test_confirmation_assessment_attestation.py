from __future__ import annotations

import importlib


MODULE = (
    "src.research.analysis.confirmation_assessment_attestation"
)


def test_confirmation_assessment_attestation_module_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "compute_confirmation_assessment_attestation_identity",
    )


def test_confirmation_assessment_attestation_identity_is_deterministic() -> None:
    module = importlib.import_module(MODULE)

    first = (
        module.compute_confirmation_assessment_attestation_identity(
            registry_identity=(
                "sha256:"
                "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
                "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
            ),
            execution_identity=(
                "sha256:"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
            ),
        )
    )

    second = (
        module.compute_confirmation_assessment_attestation_identity(
            registry_identity=(
                "sha256:"
                "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
                "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
            ),
            execution_identity=(
                "sha256:"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
            ),
        )
    )

    assert first == second


def test_confirmation_assessment_attestation_identity_changes_when_registry_changes() -> None:
    module = importlib.import_module(MODULE)

    first = (
        module.compute_confirmation_assessment_attestation_identity(
            registry_identity=(
                "sha256:"
                "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
                "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
            ),
            execution_identity=(
                "sha256:"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
            ),
        )
    )

    changed = (
        module.compute_confirmation_assessment_attestation_identity(
            registry_identity=(
                "sha256:"
                "cccccccccccccccccccccccccccccccc"
                "cccccccccccccccccccccccccccccccc"
            ),
            execution_identity=(
                "sha256:"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
            ),
        )
    )

    assert first != changed
