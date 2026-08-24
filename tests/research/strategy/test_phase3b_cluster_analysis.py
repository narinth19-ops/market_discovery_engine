from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase3b_cluster_analysis_exists() -> None:
    from src.research.strategy.phase3b_cluster_analysis import (
        Phase3BClusterAnalysis,
    )

    assert is_dataclass(Phase3BClusterAnalysis)


def test_phase3b_cluster_analysis_is_frozen_identity_bound() -> None:
    from src.research.strategy.phase3b_cluster_analysis import (
        Phase3BClusterAnalysis,
    )

    assert Phase3BClusterAnalysis.__dataclass_params__.frozen

    names = {
        field.name
        for field in fields(Phase3BClusterAnalysis)
    }

    assert names == {
        "pattern_analysis_identity",
        "cluster_analysis_identity",
    }


def test_phase3b_cluster_analysis_requires_sha256_identities() -> None:
    from src.research.strategy.phase3b_cluster_analysis import (
        Phase3BClusterAnalysis,
    )

    try:
        Phase3BClusterAnalysis(
            pattern_analysis_identity="",
            cluster_analysis_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "noncanonical identities must fail"
        )


def test_phase3b_cluster_analysis_preserves_lineage_boundary() -> None:
    from src.research.strategy.phase3b_cluster_analysis import (
        Phase3BClusterAnalysis,
    )

    obj = Phase3BClusterAnalysis(
        pattern_analysis_identity=(
            "sha256:" + "a" * 64
        ),
        cluster_analysis_identity=(
            "sha256:" + "b" * 64
        ),
    )

    assert obj.pattern_analysis_identity.startswith("sha256:")
    assert obj.cluster_analysis_identity.startswith("sha256:")
