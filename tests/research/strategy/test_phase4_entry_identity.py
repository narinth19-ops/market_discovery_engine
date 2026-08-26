from src.research.strategy.phase4_entry_identity import (
    compute_phase4_entry_identity,
)


CLOSURE = (
    "sha256:"
    "cf0620c0da6c29422ec03b52ebd56fa667c7326d2a6d422f5d55bf718cdb3b52"
)


def test_identity_is_deterministic() -> None:
    first = compute_phase4_entry_identity(
        phase3b_closure_manifest_identity=CLOSURE,
    )
    second = compute_phase4_entry_identity(
        phase3b_closure_manifest_identity=CLOSURE,
    )

    assert first == second
    assert first.startswith("sha256:")
    assert len(first) == 71


def test_identity_changes_with_closure_manifest() -> None:
    first = compute_phase4_entry_identity(
        phase3b_closure_manifest_identity=CLOSURE,
    )
    second = compute_phase4_entry_identity(
        phase3b_closure_manifest_identity="sha256:" + "a" * 64,
    )

    assert first != second
