from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase4_entry_boundary_exists() -> None:
    from src.research.strategy.phase4_entry_boundary import (
        Phase4EntryBoundary,
    )

    assert is_dataclass(Phase4EntryBoundary)


def test_phase4_entry_boundary_is_frozen_identity_bound() -> None:
    from src.research.strategy.phase4_entry_boundary import (
        Phase4EntryBoundary,
    )

    assert Phase4EntryBoundary.__dataclass_params__.frozen

    names = {
        field.name
        for field in fields(Phase4EntryBoundary)
    }

    assert names == {
        "phase3b_closure_manifest_identity",
        "phase4_entry_identity",
    }


def test_phase4_entry_boundary_requires_sha256_identities() -> None:
    from src.research.strategy.phase4_entry_boundary import (
        Phase4EntryBoundary,
    )

    try:
        Phase4EntryBoundary(
            phase3b_closure_manifest_identity="",
            phase4_entry_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "noncanonical identities must fail"
        )


def test_phase4_entry_boundary_preserves_phase3b_handoff_lineage() -> None:
    from src.research.strategy.phase4_entry_boundary import (
        Phase4EntryBoundary,
    )

    obj = Phase4EntryBoundary(
        phase3b_closure_manifest_identity=(
            "sha256:" + "a" * 64
        ),
        phase4_entry_identity=(
            "sha256:" + "b" * 64
        ),
    )

    assert obj.phase3b_closure_manifest_identity.startswith(
        "sha256:"
    )
    assert obj.phase4_entry_identity.startswith(
        "sha256:"
    )
