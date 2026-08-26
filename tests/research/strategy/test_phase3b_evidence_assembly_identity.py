from src.research.strategy.phase3b_evidence_assembly_identity import (
    compute_phase3b_evidence_assembly_identity,
)


def _inputs() -> dict[str, str]:
    return {
        "execution_identity": "sha256:" + "a" * 64,
        "canonical_pattern_identity": "sha256:" + "b" * 64,
        "cluster_identity": "sha256:" + "c" * 64,
        "stability_identity": "sha256:" + "d" * 64,
        "survival_identity": "sha256:" + "e" * 64,
    }


def test_identity_is_deterministic() -> None:
    first = compute_phase3b_evidence_assembly_identity(**_inputs())
    second = compute_phase3b_evidence_assembly_identity(**_inputs())

    assert first == second
    assert first.startswith("sha256:")
    assert len(first) == 71


def test_identity_changes_if_any_lineage_changes() -> None:
    base = _inputs()
    original = compute_phase3b_evidence_assembly_identity(**base)

    for key in tuple(base):
        changed = dict(base)
        changed[key] = "sha256:" + "f" * 64

        assert (
            compute_phase3b_evidence_assembly_identity(**changed)
            != original
        )
