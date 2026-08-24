from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase3b_evidence_package_exists() -> None:
    from src.research.strategy.phase3b_evidence_package import (
        Phase3BEvidencePackage,
    )

    assert is_dataclass(Phase3BEvidencePackage)


def test_phase3b_evidence_package_is_frozen_identity_bound() -> None:
    from src.research.strategy.phase3b_evidence_package import (
        Phase3BEvidencePackage,
    )

    assert Phase3BEvidencePackage.__dataclass_params__.frozen

    names = {
        field.name
        for field in fields(Phase3BEvidencePackage)
    }

    assert names == {
        "evidence_assembly_identity",
        "package_identity",
    }


def test_phase3b_evidence_package_requires_sha256_identities() -> None:
    from src.research.strategy.phase3b_evidence_package import (
        Phase3BEvidencePackage,
    )

    try:
        Phase3BEvidencePackage(
            evidence_assembly_identity="",
            package_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "noncanonical identities must fail"
        )


def test_phase3b_evidence_package_preserves_evidence_lineage_boundary() -> None:
    from src.research.strategy.phase3b_evidence_package import (
        Phase3BEvidencePackage,
    )

    obj = Phase3BEvidencePackage(
        evidence_assembly_identity="sha256:" + "a" * 64,
        package_identity="sha256:" + "b" * 64,
    )

    assert obj.evidence_assembly_identity.startswith(
        "sha256:"
    )
