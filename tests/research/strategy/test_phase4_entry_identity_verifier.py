from src.research.strategy.phase4_entry_identity import (
    compute_phase4_entry_identity,
)
from src.research.strategy.phase4_entry_identity_verifier import (
    verify_phase4_entry_identity,
)


CLOSURE = (
    "sha256:"
    "cf0620c0da6c29422ec03b52ebd56fa667c7326d2a6d422f5d55bf718cdb3b52"
)


def test_verifier_accepts_exact_identity() -> None:
    expected = compute_phase4_entry_identity(
        phase3b_closure_manifest_identity=CLOSURE,
    )

    assert verify_phase4_entry_identity(
        phase3b_closure_manifest_identity=CLOSURE,
        expected_identity=expected,
    )


def test_verifier_rejects_mutated_closure_manifest() -> None:
    expected = compute_phase4_entry_identity(
        phase3b_closure_manifest_identity=CLOSURE,
    )

    assert not verify_phase4_entry_identity(
        phase3b_closure_manifest_identity="sha256:" + "a" * 64,
        expected_identity=expected,
    )


def test_verifier_rejects_malformed_expected_identity() -> None:
    assert not verify_phase4_entry_identity(
        phase3b_closure_manifest_identity=CLOSURE,
        expected_identity="invalid",
    )
