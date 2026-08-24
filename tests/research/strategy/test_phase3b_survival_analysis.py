from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase3b_survival_analysis_exists() -> None:
    from src.research.strategy.phase3b_survival_analysis import (
        Phase3BSurvivalAnalysis,
    )

    assert is_dataclass(Phase3BSurvivalAnalysis)


def test_phase3b_survival_analysis_is_frozen_identity_bound() -> None:
    from src.research.strategy.phase3b_survival_analysis import (
        Phase3BSurvivalAnalysis,
    )

    assert (
        Phase3BSurvivalAnalysis
        .__dataclass_params__
        .frozen
    )

    names = {
        field.name
        for field in fields(
            Phase3BSurvivalAnalysis
        )
    }

    assert names == {
        "stability_analysis_identity",
        "survival_analysis_identity",
    }


def test_phase3b_survival_analysis_requires_sha256_identities() -> None:
    from src.research.strategy.phase3b_survival_analysis import (
        Phase3BSurvivalAnalysis,
    )

    try:
        Phase3BSurvivalAnalysis(
            stability_analysis_identity="",
            survival_analysis_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "noncanonical identities must fail"
        )


def test_phase3b_survival_analysis_preserves_stability_lineage_boundary() -> None:
    from src.research.strategy.phase3b_survival_analysis import (
        Phase3BSurvivalAnalysis,
    )

    obj = Phase3BSurvivalAnalysis(
        stability_analysis_identity=(
            "sha256:" + "a" * 64
        ),
        survival_analysis_identity=(
            "sha256:" + "b" * 64
        ),
    )

    assert obj.stability_analysis_identity.startswith(
        "sha256:"
    )

    assert obj.survival_analysis_identity.startswith(
        "sha256:"
    )
