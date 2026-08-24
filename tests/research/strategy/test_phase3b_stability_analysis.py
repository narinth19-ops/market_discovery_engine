from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase3b_stability_analysis_exists() -> None:
    from src.research.strategy.phase3b_stability_analysis import (
        Phase3BStabilityAnalysis,
    )

    assert is_dataclass(Phase3BStabilityAnalysis)


def test_phase3b_stability_analysis_is_frozen_identity_bound() -> None:
    from src.research.strategy.phase3b_stability_analysis import (
        Phase3BStabilityAnalysis,
    )

    assert Phase3BStabilityAnalysis.__dataclass_params__.frozen

    names = {
        field.name
        for field in fields(
            Phase3BStabilityAnalysis
        )
    }

    assert names == {
        "cluster_analysis_identity",
        "stability_analysis_identity",
    }


def test_phase3b_stability_analysis_requires_sha256_identities() -> None:
    from src.research.strategy.phase3b_stability_analysis import (
        Phase3BStabilityAnalysis,
    )

    try:
        Phase3BStabilityAnalysis(
            cluster_analysis_identity="",
            stability_analysis_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "noncanonical identities must fail"
        )


def test_phase3b_stability_analysis_preserves_cluster_lineage_boundary() -> None:
    from src.research.strategy.phase3b_stability_analysis import (
        Phase3BStabilityAnalysis,
    )

    obj = Phase3BStabilityAnalysis(
        cluster_analysis_identity=(
            "sha256:" + "a" * 64
        ),
        stability_analysis_identity=(
            "sha256:" + "b" * 64
        ),
    )

    assert obj.cluster_analysis_identity.startswith(
        "sha256:"
    )
    assert obj.stability_analysis_identity.startswith(
        "sha256:"
    )
