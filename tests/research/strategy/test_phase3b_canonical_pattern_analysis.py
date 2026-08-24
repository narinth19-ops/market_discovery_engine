from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase3b_canonical_pattern_analysis_exists() -> None:
    from src.research.strategy.phase3b_canonical_pattern_analysis import (
        Phase3BCanonicalPatternAnalysis,
    )

    assert is_dataclass(Phase3BCanonicalPatternAnalysis)


def test_phase3b_canonical_pattern_analysis_is_frozen_identity_bound() -> None:
    from src.research.strategy.phase3b_canonical_pattern_analysis import (
        Phase3BCanonicalPatternAnalysis,
    )

    assert (
        Phase3BCanonicalPatternAnalysis
        .__dataclass_params__
        .frozen
    )

    names = {
        field.name
        for field in fields(
            Phase3BCanonicalPatternAnalysis
        )
    }

    assert names == {
        "phase3_batch_result_identity",
        "pattern_identity",
        "cluster_identity",
    }


def test_phase3b_canonical_pattern_analysis_requires_sha256_identities() -> None:
    from src.research.strategy.phase3b_canonical_pattern_analysis import (
        Phase3BCanonicalPatternAnalysis,
    )

    try:
        Phase3BCanonicalPatternAnalysis(
            phase3_batch_result_identity="",
            pattern_identity="",
            cluster_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "noncanonical identities must fail closed"
        )


def test_phase3b_canonical_pattern_analysis_preserves_candidate_lineage_boundary() -> None:
    from src.research.strategy.phase3b_canonical_pattern_analysis import (
        Phase3BCanonicalPatternAnalysis,
    )

    obj = Phase3BCanonicalPatternAnalysis(
        phase3_batch_result_identity="sha256:" + "a" * 64,
        pattern_identity="sha256:" + "b" * 64,
        cluster_identity="sha256:" + "c" * 64,
    )

    assert obj.phase3_batch_result_identity.startswith(
        "sha256:"
    )
