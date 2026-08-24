from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase3b_closure_manifest_exists() -> None:
    from src.research.strategy.phase3b_closure_manifest import (
        Phase3BClosureManifest,
    )

    assert is_dataclass(Phase3BClosureManifest)


def test_phase3b_closure_manifest_is_frozen_identity_bound() -> None:
    from src.research.strategy.phase3b_closure_manifest import (
        Phase3BClosureManifest,
    )

    assert Phase3BClosureManifest.__dataclass_params__.frozen

    names = {
        field.name
        for field in fields(Phase3BClosureManifest)
    }

    assert names == {
        "phase3b_identity",
        "closure_manifest_identity",
    }


def test_phase3b_closure_manifest_requires_sha256_identities() -> None:
    from src.research.strategy.phase3b_closure_manifest import (
        Phase3BClosureManifest,
    )

    try:
        Phase3BClosureManifest(
            phase3b_identity="",
            closure_manifest_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "noncanonical identities must fail"
        )


def test_phase3b_closure_manifest_preserves_boundary_lineage() -> None:
    from src.research.strategy.phase3b_closure_manifest import (
        Phase3BClosureManifest,
    )

    obj = Phase3BClosureManifest(
        phase3b_identity="sha256:" + "a" * 64,
        closure_manifest_identity="sha256:" + "b" * 64,
    )

    assert obj.phase3b_identity.startswith("sha256:")
    assert obj.closure_manifest_identity.startswith("sha256:")
