from src.research.strategy.phase3b_closure_manifest_identity import (
    compute_phase3b_closure_manifest_identity,
)


def test_identity_is_deterministic() -> None:
    upstream = "sha256:" + "a" * 64

    first = compute_phase3b_closure_manifest_identity(
        phase3b_identity=upstream,
    )
    second = compute_phase3b_closure_manifest_identity(
        phase3b_identity=upstream,
    )

    assert first == second
    assert first.startswith("sha256:")
    assert len(first) == 71


def test_identity_changes_with_phase3b_identity() -> None:
    first = compute_phase3b_closure_manifest_identity(
        phase3b_identity="sha256:" + "a" * 64,
    )
    second = compute_phase3b_closure_manifest_identity(
        phase3b_identity="sha256:" + "b" * 64,
    )

    assert first != second
