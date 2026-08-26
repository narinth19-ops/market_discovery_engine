from src.research.strategy.phase3b_evidence_assembly_identity import (
    compute_phase3b_evidence_assembly_identity,
)
from src.research.strategy.phase3b_evidence_assembly_identity_verifier import (
    verify_phase3b_evidence_assembly_identity,
)


def _inputs() -> dict[str, str]:
    return {
        "execution_identity": "sha256:" + "a" * 64,
        "canonical_pattern_identity": "sha256:" + "b" * 64,
        "cluster_identity": "sha256:" + "c" * 64,
        "stability_identity": "sha256:" + "d" * 64,
        "survival_identity": "sha256:" + "e" * 64,
    }


def test_verifier_accepts_exact_identity() -> None:
    inputs = _inputs()
    expected = compute_phase3b_evidence_assembly_identity(**inputs)

    assert verify_phase3b_evidence_assembly_identity(
        **inputs,
        expected_identity=expected,
    )


def test_verifier_rejects_lineage_mutation() -> None:
    inputs = _inputs()
    expected = compute_phase3b_evidence_assembly_identity(**inputs)

    inputs["survival_identity"] = "sha256:" + "f" * 64

    assert not verify_phase3b_evidence_assembly_identity(
        **inputs,
        expected_identity=expected,
    )


def test_verifier_rejects_malformed_expected_identity() -> None:
    assert not verify_phase3b_evidence_assembly_identity(
        **_inputs(),
        expected_identity="invalid",
    )
