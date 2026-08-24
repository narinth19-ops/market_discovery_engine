from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase3b_evidence_assembly_exists() -> None:
    from src.research.strategy.phase3b_evidence_assembly import (
        Phase3BEvidenceAssembly,
    )

    assert is_dataclass(Phase3BEvidenceAssembly)


def test_phase3b_evidence_assembly_is_frozen_identity_bound() -> None:
    from src.research.strategy.phase3b_evidence_assembly import (
        Phase3BEvidenceAssembly,
    )

    assert Phase3BEvidenceAssembly.__dataclass_params__.frozen

    names = {
        field.name
        for field in fields(Phase3BEvidenceAssembly)
    }

    assert names == {
        "execution_identity",
        "canonical_pattern_identity",
        "cluster_identity",
        "stability_identity",
        "survival_identity",
        "evidence_identity",
    }


def test_phase3b_evidence_assembly_requires_sha256_identities() -> None:
    from src.research.strategy.phase3b_evidence_assembly import (
        Phase3BEvidenceAssembly,
    )

    try:
        Phase3BEvidenceAssembly(
            execution_identity="",
            canonical_pattern_identity="",
            cluster_identity="",
            stability_identity="",
            survival_identity="",
            evidence_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "noncanonical identities must fail"
        )


def test_phase3b_evidence_assembly_preserves_lineage_boundary() -> None:
    from src.research.strategy.phase3b_evidence_assembly import (
        Phase3BEvidenceAssembly,
    )

    obj = Phase3BEvidenceAssembly(
        execution_identity="sha256:" + "a" * 64,
        canonical_pattern_identity="sha256:" + "b" * 64,
        cluster_identity="sha256:" + "c" * 64,
        stability_identity="sha256:" + "d" * 64,
        survival_identity="sha256:" + "e" * 64,
        evidence_identity="sha256:" + "f" * 64,
    )

    assert obj.execution_identity.startswith("sha256:")
