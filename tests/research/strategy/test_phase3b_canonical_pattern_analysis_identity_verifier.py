from src.research.strategy.phase3b_canonical_pattern_analysis_identity import (
    compute_phase3b_canonical_pattern_analysis_identity,
)
from src.research.strategy.phase3b_canonical_pattern_analysis_identity_verifier import (
    verify_phase3b_canonical_pattern_analysis_identity,
)


def _inputs() -> dict[str, str]:
    return {
        "phase3_batch_result_identity": "sha256:" + "a" * 64,
        "pattern_identity": "sha256:" + "b" * 64,
        "cluster_identity": "sha256:" + "c" * 64,
    }


def test_verifier_accepts_exact_identity() -> None:
    inputs = _inputs()
    expected = compute_phase3b_canonical_pattern_analysis_identity(**inputs)

    assert verify_phase3b_canonical_pattern_analysis_identity(
        **inputs,
        expected_identity=expected,
    )


def test_verifier_rejects_lineage_mutation() -> None:
    inputs = _inputs()
    expected = compute_phase3b_canonical_pattern_analysis_identity(**inputs)

    inputs["cluster_identity"] = "sha256:" + "d" * 64

    assert not verify_phase3b_canonical_pattern_analysis_identity(
        **inputs,
        expected_identity=expected,
    )


def test_verifier_rejects_malformed_expected_identity() -> None:
    assert not verify_phase3b_canonical_pattern_analysis_identity(
        **_inputs(),
        expected_identity="not-a-sha256",
    )
