from src.research.strategy.phase3b_survival_analysis_identity import (
    compute_phase3b_survival_analysis_identity,
)
from src.research.strategy.phase3b_survival_analysis_identity_verifier import (
    verify_phase3b_survival_analysis_identity,
)


def test_verifier_accepts_exact_identity() -> None:
    upstream = "sha256:" + "a" * 64
    expected = compute_phase3b_survival_analysis_identity(
        stability_analysis_identity=upstream,
    )

    assert verify_phase3b_survival_analysis_identity(
        stability_analysis_identity=upstream,
        expected_identity=expected,
    )


def test_verifier_rejects_mutated_lineage() -> None:
    expected = compute_phase3b_survival_analysis_identity(
        stability_analysis_identity="sha256:" + "a" * 64,
    )

    assert not verify_phase3b_survival_analysis_identity(
        stability_analysis_identity="sha256:" + "b" * 64,
        expected_identity=expected,
    )


def test_verifier_rejects_malformed_expected_identity() -> None:
    assert not verify_phase3b_survival_analysis_identity(
        stability_analysis_identity="sha256:" + "a" * 64,
        expected_identity="invalid",
    )
