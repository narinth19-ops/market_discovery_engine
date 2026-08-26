from src.research.strategy.phase3b_canonical_pattern_analysis_identity import (
    compute_phase3b_canonical_pattern_analysis_identity,
)


def test_identity_is_deterministic_and_lineage_bound() -> None:
    phase3_result = (
        "sha256:cba99d0dd707cc1be5bcec177ee649fbb88984ffb390a02d558a67bac5e1be7f"
    )
    pattern = "sha256:" + "b" * 64
    cluster = "sha256:" + "c" * 64

    first = compute_phase3b_canonical_pattern_analysis_identity(
        phase3_batch_result_identity=phase3_result,
        pattern_identity=pattern,
        cluster_identity=cluster,
    )
    second = compute_phase3b_canonical_pattern_analysis_identity(
        phase3_batch_result_identity=phase3_result,
        pattern_identity=pattern,
        cluster_identity=cluster,
    )

    assert first == second
    assert first.startswith("sha256:")
    assert len(first) == 71


def test_identity_changes_if_lineage_changes() -> None:
    base = dict(
        phase3_batch_result_identity="sha256:" + "a" * 64,
        pattern_identity="sha256:" + "b" * 64,
        cluster_identity="sha256:" + "c" * 64,
    )

    original = compute_phase3b_canonical_pattern_analysis_identity(**base)

    changed = dict(base)
    changed["cluster_identity"] = "sha256:" + "d" * 64

    assert (
        compute_phase3b_canonical_pattern_analysis_identity(**changed)
        != original
    )
